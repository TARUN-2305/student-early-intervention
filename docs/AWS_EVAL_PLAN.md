# AWS GPU run: check-in evaluation (Stage 4)

## Why AWS, and only here

The tabular risk models train in seconds on the laptop, so they stay local. The AWS GPU is used only for the **simulated-student evaluation of the AI check-in**, which compares interviewer models, including a 4B model that runs too slowly on this CPU (i3-1220P, 8 GB RAM, no CUDA).

**The Review 2 demo never depends on AWS.** The live demo runs on the laptop.

## Budget

- **Hard cap:** $15 of your credits.
- **Expected spend:** about $2–4.
- Every price is re-checked with the AWS Pricing API before launch. You confirm the instance type, hours and estimate before anything starts.

## What runs where

| Where | What |
|---|---|
| Laptop | The evaluation harness (`eval/`), the check-in engine code, all results files |
| AWS instance | **Only Ollama**, serving the interviewer candidates (qwen2.5:1.5b, qwen3:4b, optionally qwen3:8b) and the student simulator (qwen3:8b) |
| Link | An SSH tunnel, `localhost:11435 → instance:11434`. Ollama is never exposed to the internet. |

The personas are synthetic, so no real student data leaves the laptop. Groq stays as a fallback simulator only.

## Instance

- **Primary:** `g4dn.xlarge` (1× NVIDIA T4 16 GB, 4 vCPU, 16 GB RAM), on-demand, `us-east-1`. Reference price is about $0.53/hour; verify before launch.
- **Fallback:** `g6.xlarge` (NVIDIA L4 24 GB), about $0.80/hour; verify before launch.
- **Image:** AWS Deep Learning Base GPU AMI (Ubuntu 22.04, NVIDIA driver preinstalled), resolved from its public SSM parameter at launch.
- **Disk:** 60 GB gp3 (the models need about 10 GB).
- **Network:** a new security group allowing SSH (port 22) **only from your current public IP**, and a key pair created for this run. The key lives in `.aws-run/`, which is git-ignored.

## Cost guards (all of them, not one)

1. **Self-terminating instance.** `InstanceInitiatedShutdownBehavior=terminate`, plus `shutdown -h +240` in user-data. The instance deletes itself after 4 hours even if everything else fails.
2. **Teardown script.** It terminates the instance and deletes the security group and key pair, then confirms with `describe-instances` that the state is `terminated`.
3. **AWS Budget alert at $15.** It emails at 50% and 100% of the cap. Creating it changes an account setting, so it needs your OK. The first two budgets are free.
4. **Cost record.** The actual hours and cost go into `artifacts/review2/eval/aws_run.json` for the resource-management slide.

**Estimate:** 4 h × ~$0.53 ≈ $2.10, plus under $0.10 of storage, for about **$2.20**. Even the fallback instance for the full 4 hours is about $3.30.

## Before run day

1. **You sign in:** run `& "C:\Program Files\Amazon\AWSCLIV2\aws.exe" login` in your terminal. The CLI session has expired, and Claude does not handle sign-in.
   - Use the full path: an older pip-installed AWS CLI v1 (`Python313\Scripts\aws.cmd`) comes first on PATH and has no `login` command. CLI v2 (2.37.4) is installed in Program Files. Claude's AWS commands use the v2 path too.
2. **GPU quota check.** New accounts often have **0 vCPUs** for "Running On-Demand G and VT instances"; we need at least 4.
   - After you sign in, Claude checks it with `aws service-quotas get-service-quota --service-code ec2 --quota-code L-DB2E81BA`.
   - If it is 0, request an increase **the same day**, because approval can take hours to days.
3. **Confirm pricing** with `aws pricing get-products` for the chosen instance and region.

## Run day (Sat 5 or Sun 6 Dec)

1. `scripts/aws/launch_eval_gpu.ps1`: creates the key pair and security group, launches the instance with user-data that installs Ollama and pulls the models, then waits until the models are ready.
2. Open the tunnel and run `eval/run_eval.py --ollama-url http://localhost:11435`. Results go to `artifacts/review2/eval/`.
3. `scripts/aws/teardown_eval_gpu.ps1`: terminates everything, verifies it, and records hours and cost.

## Fallback (no quota or no time)

Run a smaller evaluation on the laptop overnight: 1.5B vs 4B, fewer personas, with the simulator on Groq (synthetic personas only). Report it as a smaller run.
