import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.symbol.Reference;
import ghidra.program.model.symbol.ReferenceIterator;

public class Xrefs extends GhidraScript {
    @Override
    public void run() throws Exception {
        for (String s : getScriptArgs()) {
            long v = Long.decode(s);
            Address a = currentProgram.getAddressFactory().getDefaultAddressSpace().getAddress(v);
            println("### XREFS to " + a);
            ReferenceIterator it = currentProgram.getReferenceManager().getReferencesTo(a);
            int n = 0;
            while (it.hasNext()) {
                Reference r = it.next();
                println("REF from=" + r.getFromAddress() + " type=" + r.getReferenceType());
                n++;
            }
            println("### count=" + n);
        }
    }
}
