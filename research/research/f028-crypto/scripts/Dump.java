import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Instruction;
import ghidra.program.model.listing.InstructionIterator;

public class Dump extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        long start = Long.decode(args[0]);
        int count = Integer.decode(args[1]);
        Address a = currentProgram.getAddressFactory().getDefaultAddressSpace().getAddress(start);
        disassemble(a);
        InstructionIterator it = currentProgram.getListing().getInstructions(a, true);
        int i = 0;
        while (it.hasNext() && i < count) {
            Instruction ins = it.next();
            println("DIS: " + ins.getAddress() + "  " + ins.toString());
            i++;
        }
        println("done i=" + i);
    }
}
