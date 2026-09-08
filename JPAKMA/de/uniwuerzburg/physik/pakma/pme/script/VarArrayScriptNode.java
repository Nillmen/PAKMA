package de.uniwuerzburg.physik.pakma.pme.script;


public class VarArrayScriptNode extends LValueScriptNode {
    private ScriptNode array;
    private ScriptNode index;

    public VarArrayScriptNode( ScriptNode array, ScriptNode index ) {
        this.array = (array==null)?ScriptNode.NULL:array;
        this.index = (index==null)?ScriptNode.NULL:index;
    }

    public DataObj eval() {
        DataObj obj = array.eval();
        if ( obj instanceof ArrayDataObj )
            return ((ArrayDataObj)obj).getValue(
                               (int)index.eval().getIntValue() );
        else
            return obj;
    }

    public void setValue( DataObj value ) {
        DataObj obj = array.eval();
        if ( obj instanceof ArrayDataObj ) {
            ((ArrayDataObj)obj).setValue(
                             (int)index.eval().getIntValue(), value );
        } else {
            if ( array instanceof LValueScriptNode ) {
                ArrayDataObj a = new ArrayDataObj();
                a.setValue( (int)index.eval().getIntValue(), value );
                ((LValueScriptNode)array).setValue( a );
            }
        }
    }

    public boolean isTrue() {
        return eval().isTrue();
    }

    public boolean isConst() {
        return false;
    }

    public String toString() {
        return array.toString()+"["+index.toString()+"]";
    }
}
