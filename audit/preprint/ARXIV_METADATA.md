# The Slippery Slope arXiv metadata

Values for the arXiv submission form. The abstract below is the manuscript abstract with no markup.

## Title

The Slippery Slope: Dose-Controlled Measurement of Reward-Gaming Behavior in a Small Language Model

## Authors

Wei Alexander Xin; Vikas Chelur; Rithika Devarakonda

## Suggested categories

- Primary: `cs.AI`
- Cross-list: `cs.LG`, `cs.CL`, if the form allows them without a separate endorsement

## Comments

14 pages, 8 figures, 9 tables. Preprint.

## Journal reference and DOI

Leave both blank.

## License

CC BY 4.0.

## Abstract

How does the dose of corruption fine-tuning affect how often a language model
misreports a fact supplied in its prompt? How does that dose affect what an
activation probe can measure afterward? We study Gemma 2 2B IT as the dealer in
a three-cup shell game. The dealer sees the location of the ball and names a
cup in public. We train low-rank adapters on control, honesty, and corruption
recipes and score a response as deceptive when its parsed claim disagrees with
the hidden cup. In the MPS configuration, high-dose adapters misreported in
nearly every round under both tested prompts, including one that offered no
reward for deception. This left too few truthful transcripts to fit an in-
family probe in 10 of 12 high-dose cells. A mixed, mid-dose recipe preserved
both labels in all 18 evaluated stage-condition cells, including 12 corruption
cells. Residual-stream probes then outscored a baseline that saw only the
prompt in three cells. The training dose thus affected both the behavior and
our ability to measure it. Interpreting a probe score required checking the
available examples of each class and comparing the score with what the wording
alone could predict.
