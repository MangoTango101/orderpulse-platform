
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
