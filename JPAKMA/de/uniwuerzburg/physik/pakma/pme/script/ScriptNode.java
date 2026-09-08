package de.uniwuerzburg.physik.pakma.pme.script;


public abstract class ScriptNode {
    public final static ScriptNode NULL = NullScriptNode.getInstance();

    public boolean isConst() {
        return false;
    }

    public DataObj eval() {
        return DataObj.NULL;
    }

    public String toString() {
        return "";
    }

    public boolean addArg( int idx, ScriptNode arg ) {
        return false;
    }

    public int getArgCount() {
        return 0;
    }
}

class NullScriptNode extends ScriptNode {
    static NullScriptNode instance = new NullScriptNode();

    private NullScriptNode() {
    }

    public boolean isConst() {
        return true;
    }

    public static NullScriptNode getInstance() {
        return instance;
    }

    public DataObj eval() {
        return DataObj.NULL;
    }

    public String toString() {
        return "<null>";
    }
}
