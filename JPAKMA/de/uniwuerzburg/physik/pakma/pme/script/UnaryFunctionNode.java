package de.uniwuerzburg.physik.pakma.pme.script;


public abstract class UnaryFunctionNode extends FunctionNode {
    protected ScriptNode arg  = ScriptNode.NULL;

    public int getArgCount() {
        return 1;
    }

    public boolean addArg( int idx, ScriptNode arg ) {
        if ( arg==null )
            arg = ScriptNode.NULL;
        switch ( idx ) {
        case 0: this.arg = arg; break;
        default: return false;
        }
        return true;
    }

    protected ScriptNode getArg( int idx ) {
        return idx==0?arg:null;
    }

    public boolean isConst() {
        return arg.isConst();
    }

    public DataObj eval() {
        return arg.eval();
    }

    public String toString() {
        return getName()+"("+getArg( 0 ).toString()+")";
    }
}
