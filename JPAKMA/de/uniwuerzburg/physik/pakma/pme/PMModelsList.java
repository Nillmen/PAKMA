package de.uniwuerzburg.physik.pakma.pme;

import java.util.Iterator;
import java.util.Vector;

import de.uniwuerzburg.physik.pakma.model.*;



public class PMModelsList extends Vector {
    public Vector vFromWM = new Vector();
    public Vector vToWM = new Vector();

    public PMModelsList () {
        super ();
    }

    public void build( Document doc, String s ) {
        this.clear();
        Iterator i = doc.getIterator();
        while ( i.hasNext() ) {
            String key = (String)i.next();
            Model m = doc.get( key );
            if ( !(m instanceof WidgetModel) )
                continue;
            WidgetModel wm = (WidgetModel)m;
            if ( wm.getClassName().endsWith( s ) ) {
                this.addElement( wm );
            }
        }
    }

    public void build( Document doc, PMConnectionTable ct, String s ) {
        Iterator i = doc.getIterator();
        while ( i.hasNext() ) {
            String key = (String)i.next();
            Model m = doc.get( key );
            if ( !(m instanceof WidgetModel) )
                continue;
            WidgetModel wm = (WidgetModel)m;
            if ( wm.getClassName().endsWith( s ) ) {
                addElement( wm );
                vFromWM.addElement( getFromWM( wm, ct ) );
                vToWM.addElement( getToWM( wm, ct ) );
            }
        }
    }

    private void swap( int i, int j ) {
        WidgetModel wm = (WidgetModel)get( i );
        set( i, (WidgetModel)get( j ) );
        set( j, wm );
    }

    private WidgetModel getFromWM( WidgetModel awm, PMConnectionTable ct ) {
        for ( int a = 0; a<ct.size(); a++ ) {
            if ( ((PMConnectionVector)ct.get( a )).ToCVcontains( awm ) )
                return ((PMConnectionVector)ct.get( a )).getWM();
        }
        return awm;
    }

    private WidgetModel getToWM( WidgetModel awm, PMConnectionTable ct ) {
        return (WidgetModel)((Vector)((PMConnectionVector)ct.get( ct.indexOfWM( awm ) )).getToCV() ).get( 0 );
    }

    /*
     * Bubble-Sort der Liste
     */
    public void sort( PMConnectionTable ListVector ) {
        WidgetModel wma;
        WidgetModel wmb;
        int indexOfwma;
        int indexOfwmb;

        for ( int a = 0; a<size(); a++ ) {
            for ( int b = a; b<size(); b++ ) {
                // ist Fa in Liste1 von Fb und Fb nicht in Liste1 von Fa?
                wma = (WidgetModel)get( a );
                wmb = (WidgetModel)get( b );
                indexOfwma = ListVector.indexOfWM( wma );
                indexOfwmb = ListVector.indexOfWM( wmb );
                if ( ListVector.containsWMAtIndex( wma, indexOfwmb, 1 )
                     && !ListVector.containsWMAtIndex( wmb, indexOfwma, 1 ) ) {
                    swap( a, b );
                } else {
                    // ist Fa in Liste2 von Fb und Fb nicht in Liste2 von Fa?
                    if ( ListVector.containsWMAtIndex( wma, indexOfwmb, 2 )
                         && !ListVector.containsWMAtIndex( wmb, indexOfwmb, 2 ) ) {
                        swap( a, b );
                    } else {
                        // ist Fa in Liste3 von Fb und Fb nicht in Liste3 von Fa?
                        if ( ListVector.containsWMAtIndex( wma, indexOfwmb, 3 )
                             && !ListVector.containsWMAtIndex( wmb, indexOfwma, 3 ) ) {
                            swap( a, b );
                        }
                    }
                }
            }
        }
    }
}
