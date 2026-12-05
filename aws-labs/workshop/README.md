# ECS and EKS shift handoff

A candidate answers directly, but has no ready service endpoint. Use the candidate identity, probe and last-good record to decide what your shift can safely accept. The JSON is synthetic. Its demo identities stand in for the application revision and ECR digest assigned by the actual pipeline.

```sh
python3 aws-labs/workshop/verify-release.py ecs direct
python3 aws-labs/workshop/verify-release.py ecs rollback
python3 aws-labs/workshop/verify-release.py eks stale
python3 aws-labs/workshop/verify-release.py eks wrong-image
python3 aws-labs/workshop/verify-release.py eks ready
bash aws-labs/scripts/validate-eks-cicd.sh --paths-only
```

A direct 200, yesterday's healthy release and a wrong digest yield `HOLD` and exit 1. A ready candidate or independently verified rollback returns exit 0. Start each attempt from the checked-in packet. No state is written.

| Route | Build owner and output | Deploy and verification owner |
| --- | --- | --- |
| ECS, labs 14–16 | The earlier AWS CodePipeline stage builds the demo-node-app image and pushes to ECR. Check source version, target architecture, image digest and task definition. | ECS service deploys the task definition. Use the service URL, target health and task image details. |
| EKS, labs 17–20 | The shared image build supplies ECR. Lab 20's separate CodePipeline and CodeBuild wait for the source tag and resolve the image digest. | CodeBuild applies the Helm chart using the digest. Inspect ingress, rollout and ready Service endpoints, then confirm the serving digest. |

The live owner supplies a disposable AWS account, the workload region and the distinct Terraform backend identity/region. Keep plan review and apply identities separate. For EKS, restrict deploy writes to the exercise namespace and give the observer only the reads (deployments, endpoints, pods, events, logs) needed to verify traffic and rollback. Use the existing cloud runbooks for infrastructure provisioning and review the plan before applying. Confirm cluster/ALB, ECS service/task, logs, ECR and NAT charges first. Remove ingress and workloads before networks, then check load balancers, target groups, nodes, registry retention, logs and backend state. If teardown is interrupted, refresh the plan and let the state owner resolve its lock before retrying. Keep the actual application source SHA, manifest digest, task/rollout ID, health and cleanup receipt with any live claim.
