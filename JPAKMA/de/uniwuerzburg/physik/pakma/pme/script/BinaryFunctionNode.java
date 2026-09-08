package de.uniwuerzburg.physik.pakma.pme.script;


public abstract class BinaryFunctionNode extends FunctionNode {
    protected ScriptNode larg  = ScriptNode.NULL;
    protected ScriptNode rarg  = ScriptNode.NULL;

    public int getArgCount() {
        return 2;
    }

    public boolean addArg( int idx, ScriptNode arg ) {
        if ( arg==null )
            arg = ScriptNode.NULL;
        switch ( idx ) {
        case 0: this.larg = arg; break;
        case 1: this.rarg = arg; break;
        default: return false;
        }
        return true;
    }

    protected ScriptNode getArg( int idx ) {
        switch ( idx ) {
        case 0: return larg;
        case 1: return rarg;
        default: return null;
        }
    }

    public boolean isConst() {
        return larg.isConst() && rarg.isConst();
    }

    public DataObj eval() {
        return DataObj.NULL;
    }

    public String toString() {
        return getName()+"("+getArg( 0 ).toString()+", "
            +getArg( 1 ).toString()+")";
    }
}

