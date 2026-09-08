package de.uniwuerzburg.physik.pakma.model;


/**
 * Eine ConversionException wird ausgel�st, wenn die Typumwandlung eines
 * ModelData-Attributes fehlschl�gt.
 *
 * @version $Revision: 1.2 $
 *
 * @see ModelData
 */

public class ConversionException extends Exception {
    public ConversionException() {
        super();
    }

    public ConversionException( String s ) {
        super( s );
    }
}
