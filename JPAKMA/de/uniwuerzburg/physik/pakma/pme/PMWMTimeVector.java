package de.uniwuerzburg.physik.pakma.pme;

import java.util.*;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;


public class PMWMTimeVector extends Vector {
    public PMWMTimeVector() {
        super();
    }

    /**
     * Erzeugt den TimeVector mit Zeitindex 0 f�r alle Elemente
     **/
    public int build( Document doc, PMConnectionTable v ) {
        Iterator i = doc.getIterator();
        while ( i.hasNext() ) {
            String key = (String)i.next();
            Model m = doc.get( key );
            if ( !(m instanceof WidgetModel) )
                continue;
            WidgetModel wm = (WidgetModel)m;
            if ( WidgetFactory.getPrototype( wm.getClassName() ) instanceof PMWidget ) {
                PMWMTime o = new PMWMTime( wm, 0 );
                addElement( o );
            }
        }
        //Liste aller PMWidgets erstellen mit Zeitindizes
        setupTime( v );
        //Zeitindizes f�r die von Ver�nderungsgr��en abh�ngigen Models festlegen
        setupDependentsTime( v );
        //Gr��ten Zeitindex feststellen
        return getMaxTime();
    }

    private int indexOfWM( WidgetModel wm ) {
        for ( int a = 0; a<size(); a++ ) {
            if ( ((PMWMTime)get( a )).getWM()==wm )
                return a;
        }
        return -1;
    }

    /**
     * Erh�rt den Zeitindex des WidgetModels um i;
     **/
    private void incTimeIndexOfWM( WidgetModel wm, int i ) {
        int j = getTimeIndexOfWM( wm );
        if ( j>-1 )
            setTimeIndexOfWM( wm, j+i );
    }

    /**
     * Erh�rt den Zeitindex des WidgetModels um 1;
     **/
    private void incTimeIndexOfWM( WidgetModel wm ) {
        int i = getTimeIndexOfWM( wm );
        if ( i>-1 )
            setTimeIndexOfWM( wm, i+1 );
    }

    /**
     * Setzt den Zeitindex des WidgetModels auf i;
     **/
    private void setTimeIndexOfWM( WidgetModel wm, int i ) {
        PMWMTime pmwmt = (PMWMTime)get( indexOfWM( wm ) );
        pmwmt.setTimeIndex( i );
    }

    /**
     * Liefert den Zeitindex des WidgetModels;
     **/
    public int getTimeIndexOfWM( WidgetModel wm ) {
        int i = indexOfWM( wm );
        if ( i>-1 ) {
            PMWMTime pmwmt = (PMWMTime)get( i );
            return pmwmt.getTimeIndex();
        }
        return -1;
    }

    /**
     * Liefert den gr��ten Zeitindex;
     **/
    public int getMaxTime() {
        int max = 0;
        for ( int a=0; a<size(); a++ ) {
            int i = ((PMWMTime)get( a )).getTimeIndex();
            WidgetModel wm = ((PMWMTime)get( a )).getWM();
            if ( WidgetFactory.getPrototype( wm.getClassName() ) instanceof PMVariationWidget )
                i += 1;
            if ( max<i)
                max = i;
        }
        return max;
    }

    /**
     * Zeitindizes f�r Ver�nderungsgr��en
     **/
    public void setupTime( PMConnectionTable ListVector ) {
        for ( int a=0; a<ListVector.size(); a++ ) {
            Vector v = ((PMConnectionVector)ListVector.get( a )).ListOfDependents4;
            int c = v.size();
            if ( c > 0 ) {
                for ( int b=0; b<c; b++ ) {
                    WidgetModel wm = (WidgetModel)v.get( b );
                    if ( WidgetFactory.getPrototype( wm.getClassName() ) instanceof PMVariationWidget ) {
                        incTimeIndexOfWM( wm );
                        // Jedesmal wenn eine Ver�nderungsgr��e in einer Dependents4Liste auftaucht wird ihr
                        // Zeitindex um 1 erh�ht
                    }
                }
            }
        }
    }

    /**
     * Zeitindizes f�r abh�ngige Gr��en festlegen
     **/
    public void setupDependentsTime( PMConnectionTable ListVector ) {
        for ( int a=0; a<ListVector.size(); a++ ) {
            WidgetModel wmv = ((PMConnectionVector)ListVector.get( a )).getWM();
            int tiv = getTimeIndexOfWM( wmv );
            if	( WidgetFactory.getPrototype( wmv.getClassName() ) instanceof PMVariationWidget ) {
                Vector v = ((PMConnectionVector)ListVector.get( a )).ListOfDependents4;
                int c = v.size();
                if ( c > 0 ) {
                    for ( int b=0; b<c; b++ ) {
                        WidgetModel wm = (WidgetModel)v.get( b );
                        if ( WidgetFactory.getPrototype( wm.getClassName() ) instanceof PMVariationWidget ) {
                        } else {
                            if ( tiv>=getTimeIndexOfWM( wm ) ) {
                                setTimeIndexOfWM( wm, tiv+1) ;
                            }
                        }
                    }
                }
            }
        }
    }
}







