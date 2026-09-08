package de.uniwuerzburg.physik.pakma.util.xml;



/**
 * XMLConsumer
 *
 * @version $Revision: 1.3 $
 */

public interface XMLConsumer {
    public void xmlReader( XMLReader reader );
    public void xmlElement( String name );
    public void xmlElementOpen( String name );
    public void xmlElementClose( String name );
    public void xmlAttribute( String name, String value );
    public void xmlText( String text );
}
