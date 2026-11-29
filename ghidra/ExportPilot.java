// Export decompiler text for every discovered internal function.
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionIterator;
import java.io.BufferedWriter;
import java.nio.file.Files;
import java.nio.file.Path;

public class ExportPilot extends GhidraScript {
    @Override
    public void run() throws Exception {
        DecompInterface decompiler = new DecompInterface();
        try {
            if (!decompiler.openProgram(currentProgram)) {
                throw new IllegalStateException(decompiler.getLastMessage());
            }
            String[] args = getScriptArgs();
            int exported = 0;
            try (BufferedWriter output = Files.newBufferedWriter(Path.of(args[0]))) {
                FunctionIterator functions = currentProgram.getFunctionManager().getFunctions(true);
                while (functions.hasNext()) {
                    monitor.checkCancelled();
                    Function function = functions.next();
                    if (args.length > 1 && !function.getEntryPoint().toString().equalsIgnoreCase(args[1])) {
                        continue;
                    }
                    output.write("\n/* " + function.getName() + " @ " + function.getEntryPoint() + " */\n");
                    DecompileResults result = decompiler.decompileFunction(function, 30, monitor);
                    if (args.length > 1 && !result.decompileCompleted()) {
                        throw new IllegalStateException(result.getErrorMessage());
                    }
                    output.write(result.decompileCompleted()
                        ? result.getDecompiledFunction().getC()
                        : "[Decompiler failed: " + result.getErrorMessage() + "]\n");
                    exported++;
                }
            }
            if (exported == 0) {
                throw new IllegalStateException("No matching functions exported");
            }
        } finally {
            decompiler.dispose();
        }
    }
}
