package de.uniwuerzburg.physik.pakma.pme.script;


public abstract class DataObj implements Comparable {
    public final static DataObj NULL = NullObj.getInstance();

    abstract public String getType();

    abstract public boolean isTrue();
    abstract public boolean isConst();

    abstract public long getIntValue();
    abstract public double getRealValue();
    abstract public String getStringValue();

    public DataObj getValue() { return this; }

    public DataObj op_add( DataObj value ) { return this; }
    public DataObj op_sub( DataObj value ) { return this; }
    public DataObj op_mul( DataObj value ) { return this; }
    public DataObj op_div( DataObj value ) { return this; }
    public DataObj op_neg() { return this; }
    public int op_cmp( DataObj value ) { return 0; }

    public int compareTo( Object o ) { return op_cmp( (DataObj)o ); }

    public String toString() { return getStringValue(); }
}

class NullObj extends DataObj {
    static NullObj instance = new NullObj();

    private NullObj() {
    }

    public String getType() {
        return "null";
    }

    public boolean isTrue() {
        return false;
    }

    public boolean isConst() {
        return true;
    }

    public static NullObj getInstance() {
        return instance;
    }

    public long getIntValue() {
        return 0;
    }

    public double getRealValue() {
        return 0.0;
    }

    public String getStringValue() {
        return "<null>";
    }

    public DataObj op_add( DataObj value ) {
        return value;
    }

    public DataObj op_sub( DataObj value ) {
        return value!=NULL?value.op_neg():this;
    }

    public DataObj op_mul( DataObj value ) {
        return this;
    }

    public DataObj op_div( DataObj value ) {
        return this;
    }
    
    public int op_cmp( DataObj value ) {
        // der Vergleich ist immer undefiniert und somit false
        return 0;
    }

    public String toString() {
        return "<null>";
    }
}
