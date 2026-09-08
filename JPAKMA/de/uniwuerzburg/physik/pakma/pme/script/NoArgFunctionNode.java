package de.uniwuerzburg.physik.pakma.pme.script;


public abstract class NoArgFunctionNode extends FunctionNode {
    public boolean addArg( int idx, ScriptNode arg ) {
        return false;
    }

    protected ScriptNode getArg( int idx ) {
        return null;
    }

    public boolean isConst() {
        return false;
    }

    public DataObj eval() {
        return DataObj.NULL;
    }

    public String toString() {
        return getName()+"()";
    }
}

