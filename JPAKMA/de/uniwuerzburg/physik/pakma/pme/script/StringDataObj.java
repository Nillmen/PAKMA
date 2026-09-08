package de.uniwuerzburg.physik.pakma.pme.script;


import java.io.StringWriter;

public class StringDataObj extends DataObj {
    private String data;

    public StringDataObj( String data ) {
        this.data = (data==null)?"":data;
    }

    public String getType() {
        return "string";
    }

    public boolean isTrue() {
        return data.length()>0;
    }

    public boolean isConst() {
        return true;
    }

    public long getIntValue() {
        try {
            return Integer.parseInt( data );
        } catch ( Exception e ) {
            return 0;
        }
    }

    public double getRealValue() {
        try {
            return Double.parseDouble( data );
        } catch ( Exception e ) {
            return 0.0;
        }
    }

    public String getStringValue() {
        return data;
    }

    public DataObj op_add( DataObj value ) {
        return new StringDataObj( data + value.getStringValue() );
    }

    public DataObj op_sub( DataObj value ) {
        return (new RealDataObj( getRealValue() )).op_sub( value );
    }

    public DataObj op_mul( DataObj value ) {
        long count = Math.abs( value.getIntValue() );
        StringWriter sw = new StringWriter( (int)(count*data.length()) );
        while ( count-->0 )
            sw.write( data );
        return new StringDataObj( sw.toString() );
    }

    public DataObj op_div( DataObj value ) {
        return (new RealDataObj( getRealValue() )).op_div( value );
    }

    public int op_cmp( DataObj value ) {
        if ( value==DataObj.NULL )
            return 1;
        else {
            String val = value.getStringValue();
            if ( val==data )
                return 0;
            else
                return data.compareTo( val );
        }
    }

    public String toString() {
        return "\""+getStringValue()+"\"";
    }
}
