import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Instruction;
import ghidra.program.model.listing.InstructionIterator;

public class DumpMany extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        for (int k = 0; k + 1 < args.length; k += 2) {
            long start = Long.decode(args[k]);
            int count = Integer.decode(args[k+1]);
            Address a = currentProgram.getAddressFactory().getDefaultAddressSpace().getAddress(start);
            println("### DUMP " + a + " count=" + count);
            disassemble(a);
            InstructionIterator it = currentProgram.getListing().getInstructions(a, true);
            int i = 0;
            while (it.hasNext() && i < count) {
                Instruction ins = it.next();
                println("DIS: " + ins.getAddress() + "  " + ins.toString());
                i++;
            }
            println("### done i=" + i);
        }
    }
}
