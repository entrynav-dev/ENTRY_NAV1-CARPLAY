import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.symbol.Reference;
import ghidra.program.model.symbol.ReferenceIterator;

public class RefsTo extends GhidraScript {
    @Override public void run() throws Exception {
        for (String s : getScriptArgs()) {
            Address a = toAddr(s);
            println("REFS " + a.toString() + " from " + currentProgram.getName());
            ReferenceIterator ri = currentProgram.getReferenceManager().getReferencesTo(a);
            while (ri.hasNext()) {
                Reference r = ri.next();
                println("  REF from " + r.getFromAddress() + " type=" + r.getReferenceType());
            }
        }
    }
}
