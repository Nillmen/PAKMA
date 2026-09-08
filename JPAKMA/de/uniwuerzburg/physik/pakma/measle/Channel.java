package de.uniwuerzburg.physik.pakma.measle;

import java.util.*;

/**
 * Channel
 *
 * @version $Revision: 1.2 $
 */

public class Channel {
    private Vector data;
    private String name;

    public Channel( String name ) {
        data = new Vector();
        this.name = name;
    }

    public String getName() {
        return name;
    }

    public void addValue( Object value ) {
        data.add( value );
    }

    public int size() {
        return data.size();
    }

    public Object getValue( int i ) {
        try {
            return data.get( i );
        } catch ( Exception e ) {
            return null;
        }
    }

    public String toString() {
        StringBuffer str = new StringBuffer( 4096 );
        str.append( "Channel: '" );
        str.append( name );
        str.append( "', Data: " );
        if ( data.size()>1 ) {
            str.append( data.get( 0 ) );
            for ( int i=1; i<data.size(); i++ ) {
                str.append( ", " );
                str.append( data.get( i ) );
            }
        } else
            str.append( data.size()<=0?"<empty>":data.get( 0 ) );
            
        return str.toString();
    }
}
