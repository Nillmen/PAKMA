package de.uniwuerzburg.physik.pakma.pme.script;


public class IntDataObj extends DataObj {
    private long data;

    public IntDataObj( long data ) {
        this.data = data;
    }

    public String getType() {
        return "int";
    }

    public boolean isTrue() {
        return data!=0;
    }

    public boolean isConst() {
        return true;
    }

    public long getIntValue() {
        return data;
    }

    public double getRealValue() {
        return (double)data;
    }

    public String getStringValue() {
        return String.valueOf( data );
    }

    public DataObj op_add( DataObj value ) {
        if ( value instanceof RealDataObj )
            return value.op_add( this );
        else
            return new IntDataObj( data + value.getIntValue() );
    }

    public DataObj op_sub( DataObj value ) {
        if ( value instanceof RealDataObj )
            return new RealDataObj( (double)data ).op_sub( value );
        else
            return new IntDataObj( data - value.getIntValue() );
    }

    public DataObj op_mul( DataObj value ) {
        if ( value instanceof RealDataObj )
            return value.op_mul( this );
        else
            return new IntDataObj( data * value.getIntValue() );
    }

    public DataObj op_div( DataObj value ) {
        if ( value instanceof RealDataObj )
            return new RealDataObj( (double)data ).op_div( value );
        else {
            long denom = value.getIntValue();
            long res;
            try {
                res = data / denom;
            } catch ( Exception e ) {
                if ( data>=0 )
                    res = Integer.MAX_VALUE;
                else
                    res = Integer.MIN_VALUE;
            }
            return new IntDataObj( res );
        }
    }

    public DataObj op_neg() {
        return new IntDataObj( -data );
    }

    public int op_cmp( DataObj value ) {
        if ( value==DataObj.NULL )
            return 1;
        else if ( value instanceof RealDataObj )
            return -value.op_cmp( this );
        else {
            long val = value.getIntValue();
            if ( data==val )
                return 0;
            else if ( data<val )
                return -1;
            else
                return 1;
        }
    }
}
