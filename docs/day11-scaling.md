# Day 11: Load balancing and autoscaling

## metrics-server
Installed from the upstream release manifest. On kind it also needs
--kubelet-insecure-tls, because kind's kubelets serve certificates that are
not signed by the cluster CA and metrics-server refuses to scrape them.
Without that flag the pod never becomes ready, kubectl top fails, and every
HPA reports <unknown> for its target.

## Requests, limits, and what 65 percent actually means
order-service requests 200m CPU and limits at 1 CPU.
risk-service requests less.

The HPA target of 65 percent utilisation is measured against the REQUEST,
not the limit. For order-service that is 65 percent of 200m, so roughly
130m of CPU per pod on average before it scales up. A pod can be using a
small fraction of its limit and still trigger a scale-up.

This makes requests the most important number in the manifest. Set too low
and the deployment scales constantly; set too high and it never scales.

## Observed behaviour
Baseline: 2 replicas, 50 requests at 5 workers.
Under load: 3000 requests at 40 workers.

(record: replica count, rate, p95 latency, and error count before, during,
and after)

Scale-up began within about a minute of sustained load. Scale-down did not
begin until roughly five minutes after the load stopped, which is the HPA's
default stabilisation window. That delay is deliberate: reacting instantly
to a drop would cause the replica count to oscillate on spiky traffic.

## Load balancing is not autoscaling
The Service spreads requests across whatever pods currently exist, per
request, instantly. The HPA changes how many pods exist, over tens of
seconds, based on measured CPU.

Load balancing without autoscaling distributes traffic evenly across pods
that are all equally saturated. Autoscaling without load balancing creates
pods that receive no traffic. Both are needed, and they solve different
problems.

## Limits of this measurement
Single-node kind cluster on a laptop, sharing CPU with Docker Desktop and
the load generator itself. Absolute latency numbers are not meaningful;
the relative before/after comparison and the scaling behaviour are.

CPU is the only metric driving these HPAs. Real services often scale better
on a request-rate or queue-depth metric, since CPU can lag the thing users
actually experience.
