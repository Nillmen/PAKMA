package de.uniwuerzburg.physik.pakma.pme.script;

import java.text.NumberFormat;

public class RealDataObj extends DataObj {
    private final static Formatter PLAIN_FORMAT = new PlainFormatter();
    protected static Formatter format = PLAIN_FORMAT;
    public final static RealDataObj ZERO = new RealDataObj( 0.0 );
    public final static RealDataObj PLUS_ONE = new RealDataObj( 1.0 );
    public final static RealDataObj MINUS_ONE = new RealDataObj( -1.0 );

    private double data;

    public RealDataObj( double data ) {
        this.data = data;
    }

    public String getType() {
        return "real";
    }

    public boolean isTrue() {
        return data!=0.0;
    }

    public boolean isConst() {
        return true;
    }

    public long getIntValue() {
        return (long)data;
    }

    public double getRealValue() {
        return data;
    }

    public String getStringValue() {
        return format.format( data );
    }

    public DataObj op_add( DataObj value ) {
        return new RealDataObj( data + value.getRealValue() );
    }

    public DataObj op_sub( DataObj value ) {
        return new RealDataObj( data - value.getRealValue() );
    }

    public DataObj op_mul( DataObj value ) {
        return new RealDataObj( data * value.getRealValue() );
    }

    public DataObj op_div( DataObj value ) {
        double denom = value.getRealValue();
        double res;
        try {
            res = data / denom;
        } catch ( Exception e ) {
            if ( data>=0 )
                res = Double.POSITIVE_INFINITY;
            else
                res = Double.NEGATIVE_INFINITY;
        }
        return new RealDataObj( res );
    }

    public DataObj op_neg() {
        return new RealDataObj( -data );
    }

    public int op_cmp( DataObj value ) {
        if ( value==DataObj.NULL )
            return 1;
        else {
            double val = value.getRealValue();
            if ( data<val )
                return -1;
            else if ( data>val )
                return 1;
            else
                return 0;
        }
    }
    
    // -------------------------------------------------------------------

    private interface Formatter {
        public String format( double d );
        public NumberFormat getFormat();
    }
        
    private static class PlainFormatter implements Formatter {
        public String format( double d ) {
            return String.valueOf( d );
        }

        public NumberFormat getFormat() {
            return null;
        }
    }
    
    private static class FancyFormatter implements Formatter {
        protected static NumberFormat numberFormat;

        public FancyFormatter( NumberFormat f ) {
            numberFormat = f;
        }

        public String format( double d ) {
            return numberFormat.format( d );
        }

        public NumberFormat getFormat() {
            return numberFormat;
        }
    }
    
    public static void setNumberFormat( NumberFormat nf ) {
        if ( nf==null )
            format = PLAIN_FORMAT;
        else
            format = new FancyFormatter( nf );
    }
    
    public static NumberFormat getNumberFormat() {
        return format.getFormat();
    }
}
