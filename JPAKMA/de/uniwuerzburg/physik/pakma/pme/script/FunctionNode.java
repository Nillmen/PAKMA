package de.uniwuerzburg.physik.pakma.pme.script;



public abstract class FunctionNode extends ScriptNode {
    public final static DataObj ZERO = new IntDataObj( 0 );
    public final static DataObj ONE = new IntDataObj( 1 );
    public final static DataObj TRUE = ONE;
    public final static DataObj FALSE = ZERO;

    protected ScriptNode getArg( int idx ) {
        return null; // sollte das nicht besser ScriptNode.NULL sein?
    }

    public void attach( FunctionTable ft ) {
    }

    public String getName() {
        return "";
    }

    public String toString() {
        return getName()+"(...)";
    }
}
