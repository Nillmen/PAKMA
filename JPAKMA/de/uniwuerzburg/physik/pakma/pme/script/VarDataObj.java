package de.uniwuerzburg.physik.pakma.pme.script;


public class VarDataObj extends DataObj {
    protected VarTable.VarEntry var;

    public VarDataObj( VarTable table, String name ) {
        this( table.createVar( name ) );
    }

    protected VarDataObj( VarTable.VarEntry var ) {
        this.var = var;
    }

    public VarTable.VarEntry getVar() {
        return var;
    }

    public String getType() {
        return var.getData().getType();
    }

    public boolean isTrue() {
        return var.getData().isTrue();
    }

    public boolean isConst() {
        return false;
    }

    public long getIntValue() {
        return var.getData().getIntValue();
    }

    public double getRealValue() {
        return var.getData().getRealValue();
    }

    public String getStringValue() {
        return var.getData().getStringValue();
    }

    public void setValue( DataObj value ) {
        var.setData( value );
    }

    public DataObj getValue() {
        return var.getData();
    }

    public DataObj op_add( DataObj value ) {
        return getValue().op_add( value );
    }

    public DataObj op_sub( DataObj value ) {
        return getValue().op_sub( value );
    }

    public DataObj op_mul( DataObj value ) {
        return getValue().op_mul( value );
    }

    public DataObj op_div( DataObj value ) {
        return getValue().op_div( value );
    }

    public DataObj op_neg() {
        return getValue().op_neg();
    }

    public int op_cmp( DataObj value ) {
        return getValue().op_cmp( value );
    }

    public String getName() {
        return var.getName();
    }
}
