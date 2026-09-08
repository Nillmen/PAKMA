package de.uniwuerzburg.physik.pakma.pme.script;


public class ExecutionStoppedException extends PASCLRuntimeException {
    public ExecutionStoppedException( ScriptNode node ) {
        super( node, null );
    }
}

