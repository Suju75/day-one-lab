#!/bin/zsh
# Runs inside the recorded Terminal window. Real calls; output has no account IDs.
cd ~/projects/day-one-lab
export AWS_PROFILE=personal AWS_REGION=us-west-2
V=docs/video
type_cmd(){ print -n "\e[1;32m\$\e[0m "; for ((i=1;i<=${#1};i++)); do print -rn -- "${1[i]}"; sleep 0.025; done; print; }
clear; print "\e[1;36mDay-One Lab — every new AWS launch, tested for real\e[0m\n"; sleep 2.5
type_cmd "python probes/run.py claude-managed-agents-bedrock     # real call, read-only"
.venv/bin/python probes/run.py claude-managed-agents-bedrock 2>/dev/null | python3 $V/fmt.py cma
sleep 4
type_cmd "python probes/run.py amazon-ergo"
.venv/bin/python probes/run.py amazon-ergo 2>/dev/null | python3 $V/fmt.py ergo
sleep 4
type_cmd "aws lambda invoke --function-name DayOneLab-ProbeRunner   # the daily job, run now"
aws lambda invoke --function-name DayOneLab-ProbeRunnerA0FE2DFC-XD1ElLH6Zf50 --cli-read-timeout 120 /tmp/dol_inv.json >/dev/null 2>&1
python3 $V/fmt.py lambda
sleep 5
print "\e[1;36m→ cards.json updated. Opening the live site...\e[0m"; sleep 2
