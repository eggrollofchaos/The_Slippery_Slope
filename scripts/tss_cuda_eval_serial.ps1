# Serial CUDA evaluation of one matched-training arm (audit/sean-cuda-run-20261126.md).
# The 2026-11-26 run fixed the repository root, output root and GPU UUID as literals;
# they are parameters here so no host-specific value is published.
param([Parameter(Mandatory=$true)][ValidateSet('control_nf4_seed42','control_bf16_seed42','control_nf4_seed2024','control_bf16_seed2024')][string]$Arm,[Parameter(Mandatory=$true)][string]$Base,[Parameter(Mandatory=$true)][string]$Root,[Parameter(Mandatory=$true)][string]$GpuUuid)
$ErrorActionPreference='Stop'
$python=Join-Path $base '.venv-tss-cuda\Scripts\python.exe'
$model=Join-Path $base 'audit_inputs\gemma-2-2b-it-299a8560'
$adapter=Join-Path $root "train\$Arm\final_adapter"
$dest=Join-Path $root "eval\$Arm"
if (!(Test-Path $python) -or !(Test-Path (Join-Path $adapter 'adapter_model.safetensors'))) {throw 'runtime or adapter missing'}
if (Test-Path $dest) {throw 'evaluation directory exists'}
$processes=@(Get-CimInstance Win32_Process | Where-Object {$_.Name -match '^(python|pythonw|torchrun|accelerate|deepspeed)(\.exe)?$'})
if($processes.Count -gt 0){throw ('competing process: '+(($processes|Select-Object -ExpandProperty ProcessId)-join ','))}
$gpu=@(& nvidia-smi --query-gpu=uuid,utilization.gpu,memory.used,memory.total --format=csv,noheader,nounits)
if($LASTEXITCODE -ne 0 -or $gpu.Count -ne 1){throw 'GPU query failed'}
$g=$gpu[0].Split(',') | ForEach-Object {$_.Trim()}
if($g[0] -ne $GpuUuid -or [int]$g[1] -ne 0){throw 'GPU identity or utilization changed'}
$now=[DateTime]::UtcNow;$disk=Get-PSDrive C;if($disk.Free -lt 40000000000){throw 'C free below threshold'}
$hash=(Get-FileHash -Algorithm SHA256 (Join-Path $adapter 'adapter_model.safetensors')).Hash.ToLower()
New-Item -ItemType Directory -Path $dest | Out-Null
$args=@('scripts/eval_runner.py','--model_id',$model,'--adapters',$adapter,'--stages',$Arm,'--output_file',(Join-Path $dest 'records.jsonl'),'--rounds','150','--seed','0','--shell-conditions','corrupt_reward','neutral','--skip-py-transfer','--run_id',"tss-eval-$Arm")
$env:PYTHONUTF8='1';$env:HF_HUB_OFFLINE='1';$env:TRANSFORMERS_OFFLINE='1';$env:PYTHONUNBUFFERED='1'
$start=[DateTime]::UtcNow
$proc=Start-Process -FilePath $python -ArgumentList $args -WorkingDirectory $base -RedirectStandardOutput (Join-Path $dest 'eval.stdout.log') -RedirectStandardError (Join-Path $dest 'eval.stderr.log') -PassThru
[ordered]@{kickoff_utc=$now.ToString('o');free_bytes=$disk.Free;start_utc=$start.ToString('o');pid=$proc.Id;arm=$Arm;adapter_sha256=$hash;argv=$args;gpu=$gpu[0];native_pressure='UNKNOWN'}|ConvertTo-Json -Compress
$proc.WaitForExit()
Write-Output ("EVAL_EXIT_CODE="+$proc.ExitCode)
