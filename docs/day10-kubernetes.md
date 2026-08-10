
## Incident: ClassFormatError inside the kind node
After a laptop restart, order-service crash-looped with
"ClassFormatError: Incompatible magic value 0" on org/xml/sax/ErrorHandler,
a JDK-internal class loaded by the bootstrap classloader. That located the
fault below the application entirely.

The same image ran correctly under plain Docker and printed the Spring
banner, which isolated the problem to the kind node's filesystem rather
than the build or the registry. Disk usage on the node was only 16 percent,
ruling out an out-of-space truncation. The likely cause is Docker Desktop's
VM being interrupted mid-write by the restart, leaving allocated but
unwritten blocks - a file of zero bytes is exactly "magic value 0".

kind load would not replace the corrupt layer because the tag already
existed on the node, so a new tag was required to force it in. That did not
help either, and recreating the cluster resolved it.

Takeaway: when the same artifact behaves differently in two runtimes, the
fault is in the runtime, not the artifact.

## Incident: Ingress silently missing after a batch apply
After recreating the cluster, kubectl apply -f k8s/base/ reported success
but no Ingress existed. Requests returned a bare nginx 404 - the controller
was running, it just had no rule to match.

Cause: the apply ran immediately after installing ingress-nginx, before its
admission webhook was serving. The Ingress object was rejected while the
other objects in the same batch succeeded, and the overall command did not
fail. Re-applying 07-ingress.yml on its own created it.

Two lessons. First, wait for the ingress controller pod to be Ready before
applying manifests that include an Ingress. Second, a batch apply can
partially fail without the command failing, so verify what actually exists
rather than trusting the output - the missing line in
`kubectl get pods,svc,ingress` was the tell.
