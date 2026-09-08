package de.uniwuerzburg.physik.pakma.pme.script;


public class PASCLRuntimeException extends RuntimeException {
    private ScriptNode source;
    private String message;

    public PASCLRuntimeException( ScriptNode source, String message ) {
        this.source = source;
        this.message = message;
    }

    public ScriptNode getSource() {
        return source;
    }

    public String getMessage() {
        return message;
    }
}
