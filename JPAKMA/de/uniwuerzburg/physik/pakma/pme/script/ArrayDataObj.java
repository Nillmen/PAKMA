package de.uniwuerzburg.physik.pakma.pme.script;

import java.util.*;
import java.io.*;

public class ArrayDataObj extends DataObj implements Cloneable {
    private Vector array;

    public ArrayDataObj() {
        this.array = new Vector();
    }

    public ArrayDataObj( int initialSize ) {
        this.array = new Vector( initialSize );
    }

    public ArrayDataObj( Object[] objs ) {
        // ich wollte es g�be dieses:
        //        this.array = new Vector( objs );
        // aber da haben die Sun-Leute wohl was vergessen?!?!
        synchronized( objs ) {
            this.array = new Vector( objs.length );
            for ( int i=0; i<objs.length; i++ )
                if ( objs[i] instanceof DataObj )
                    this.array.add( objs[i] );
        }
    }

    public synchronized Object clone() {
        try {
            ArrayDataObj a = (ArrayDataObj)super.clone();
            a.array = (Vector)array.clone();
            return a;
        } catch ( CloneNotSupportedException e ) {
            return null;
        }
    }

    public String getType() {
        return "array";
    }

    public boolean isTrue() {
        return getIntValue()!=0;
    }

    public boolean isConst() {
        return false;
    }

    public int getSize() {
        return array.size();
    }

    public long getIntValue() {
        return getSize();
    }

    public double getRealValue() {
        return (double)getIntValue();
    }

    public String getStringValue() {
        StringWriter s = new StringWriter();

        s.write( "{" );
        if ( getSize()>0 ) {
            s.write( getValue( 0 ).toString() );
            for ( int i=1; i<getSize(); i++ ) {
                s.write( ", " );
                s.write( getValue( i ).toString() );
            }
        }
        s.write( "}" );

        return s.toString();
    }

    public void setValue( DataObj value ) {
        if ( value instanceof ArrayDataObj ) {
            ArrayDataObj a = (ArrayDataObj)value;
            array = new Vector( (int)a.getIntValue() );
            for ( int i=0; i<a.getIntValue(); i++ )
                array.set( i, a.getValue( i ) );
        } else {
        }
    }

    public void setValue( int idx, DataObj value ) {
        if ( idx>=array.size() )
            array.setSize( idx+1 );
        else if ( idx<0 )
            idx += array.size();
        try {
            array.set( idx, value );
        } catch ( Exception e ) {
        }
    }

    public DataObj getValue( int idx ) {
        try {
            if ( idx<0 )
                idx += array.size();
            DataObj o = (DataObj)array.get( idx );
            return o==null?DataObj.NULL:o;
        } catch ( ArrayIndexOutOfBoundsException e ) {
            return DataObj.NULL;
        }
    }

    public DataObj push( DataObj value ) {
        array.add( value );
        return value;
    }

    public DataObj pop() {
        DataObj retval = getValue( -1 );
        if ( array.size()>0 )
            array.setSize( array.size()-1 );
        return retval;
    }

    public DataObj op_add( DataObj value ) {
        if ( value instanceof ArrayDataObj ) {
            ArrayDataObj a = new ArrayDataObj();
            for ( int i=getSize()-1; i>=0; i-- ) {
                DataObj v = ((ArrayDataObj)value).getValue( i );
                a.setValue( i, getValue( i ).op_add( v ) );
            }
            return a;
        } else
            return new IntDataObj( getIntValue()+value.getIntValue() );
    }

    public DataObj op_sub( DataObj value ) {
        if ( value instanceof ArrayDataObj ) {
            ArrayDataObj a = new ArrayDataObj();
            for ( int i=getSize()-1; i>=0; i-- ) {
                DataObj v = ((ArrayDataObj)value).getValue( i );
                a.setValue( i, getValue( i ).op_sub( v ) );
            }
            return a;
        } else
            return new IntDataObj( getIntValue()-value.getIntValue() );
    }

    public DataObj op_mul( DataObj value ) {
        if ( value instanceof ArrayDataObj ) {
            double p = 0;
            for ( int i=getSize()-1; i>=0; i-- ) {
                DataObj v = ((ArrayDataObj)value).getValue( i );
                p += getValue( i ).getRealValue()*v.getRealValue();
            }
            return new RealDataObj( p );
        } else {
            ArrayDataObj a = new ArrayDataObj();
            for ( int i=getSize()-1; i>=0; i-- )
                a.setValue( i, getValue( i ).op_mul( value ) );
            return a;
        }
    }

    public DataObj op_div( DataObj value ) {
        if ( value instanceof ArrayDataObj ) {
            return this;
        } else {
            ArrayDataObj a = new ArrayDataObj();
            for ( int i=getSize()-1; i>=0; i-- )
                a.setValue( i, getValue( i ).op_div( value ) );
            return a;
        }
    }

    public DataObj op_neg() {
        ArrayDataObj a = new ArrayDataObj();
        for ( int i=getSize()-1; i>=0; i-- )
            a.setValue( i, getValue( i ).op_neg() );
        return a;
    }

    public int op_cmp( DataObj value ) {
        if ( value==DataObj.NULL )
            return 1;
        else if ( value instanceof ArrayDataObj ) {
            ArrayDataObj v = (ArrayDataObj)value;
            for ( int i=0; i<getSize(); i++ ) {
                int cmp = getValue( i ).op_cmp( v.getValue( i ) );
                if ( cmp!=0 )
                    return cmp;
            }
            return 0;
        } else {
            long v = value.getIntValue();
            long a = getIntValue();
            if ( a==v )
                return 0;
            else if ( a<v )
                return -1;
            else
                return 1;
        }
    }

    public synchronized Object[] toArray() {
        try {
            return array.toArray();
        } catch( Exception e ) {
            return new DataObj[0];
        }
    }

    public String toString() {
        return getStringValue();
    }
}
