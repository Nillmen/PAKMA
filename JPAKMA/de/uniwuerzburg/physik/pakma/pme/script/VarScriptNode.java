package de.uniwuerzburg.physik.pakma.pme.script;


public class VarScriptNode extends LValueScriptNode {
    protected VarDataObj data;

    public VarScriptNode( VarDataObj data ) {
        this.data = data;
    }

    public VarDataObj getVar() {
        return data;
    }

    public boolean isTrue() {
        return data.isTrue();
    }

    public boolean isConst() {
        return false;
    }

    public DataObj eval() {
        return data.getValue();
    }

    public void setValue( DataObj value ) {
        data.setValue( value );
    }

    public String getName() {
        return data.getName();
    }

    public String toString() {
        return getName();
    }
}
