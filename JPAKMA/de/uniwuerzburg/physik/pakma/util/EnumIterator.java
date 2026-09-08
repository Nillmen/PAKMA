package de.uniwuerzburg.physik.pakma.util;

import java.util.*;


/**
 * Diese Klasse stellt einen einfachen Adapter zwischen dem
 * Iterator-Interface und einer Enumeration zur Verf�gung.
 *
 * @version $Revision: 1.2 $
 *
 * @see Enumeration
 **/

public class EnumIterator implements Iterator {
    private Enumeration enumerator;

    public EnumIterator( Enumeration enumerator ) {
        this.enumerator = enumerator;
    }

    public boolean hasNext() {
        return enumerator.hasMoreElements();
    }

    public Object next() throws NoSuchElementException {
        return enumerator.nextElement();
    }

    /**
     * Die remove()-Methode wird nicht unterst�tzt, da das
     * L�schen von Elementen aus einer Enumeration ebenfalls
     * nicht unterst�tzt wird.
     */
    public void remove() throws UnsupportedOperationException {
        throw new UnsupportedOperationException();
    }
}

