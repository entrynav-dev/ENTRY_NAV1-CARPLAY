import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Instruction;

public class LinearDump extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        long start = Long.decode(args[0]);
        int count = Integer.decode(args[1]);
        Address a = currentProgram.getAddressFactory().getDefaultAddressSpace().getAddress(start);
        for (int i = 0; i < count; i++) {
            disassemble(a);
            Instruction ins = getInstructionAt(a);
            if (ins == null) { println("BAD at " + a); break; }
            println("LIN: " + ins.getAddress() + "  " + ins.toString());
            a = a.add(ins.getLength());
        }
    }
}
