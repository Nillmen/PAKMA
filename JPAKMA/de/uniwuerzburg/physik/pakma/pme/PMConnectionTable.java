package de.uniwuerzburg.physik.pakma.pme;

import java.util.*;
import java.awt.*;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;


public class PMConnectionTable extends Vector {
    /**
     * Ueberpruefung ob der ListVector das uebergebene WidgetModel beinhaltet
     **/
    public boolean containsWM( WidgetModel wm ) {
        for ( int a = 0; a<size(); a++ ) {
            if ( ((PMConnectionVector)get( a )).WMis( wm ) )
                return true;
        }
        return false;
    }

    /**
     * Ueberpruefung ob der ListVector wm enthaelt und ob wm2 im ConnectionVector das
     * uebergebene WidgetModel beinhaltet
     **/
    public boolean containsWM2atWM( WidgetModel wm, WidgetModel wm2 ) {
        boolean b = false;
        for ( int a = 0; a<size(); a++ ) {
            PMConnectionVector cv = (PMConnectionVector)get( a );
            if ( cv.WMis( wm ) && cv.ToCVcontains( wm2 ) )
                return true;
        }
        return b;
    }

    /**
     * Liefert Index des WidgetModels innerhalb des ListVectors
     **/
    public int indexOfWM( WidgetModel wm ) {
        for ( int a = 0; a<size(); a++ ) {
            if ( ((PMConnectionVector)get( a )).WMis( wm ) )
                return a;
        }
        return -1;
    }

    /**
     * Fuegt zum i-ten Vector, der die ToModels enthaelt das uebergebene WidgetModel hinzu
     **/
    public void addToModelAtIndex( WidgetModel wm, int i ) {
        ((PMConnectionVector)get( i )).ToCV.add( wm );
    }

    /**
     * Ueberpruefung ob der ListOfDependentsK des i-ten Objekts des ListVector das uebergebene
     * WidgetModel beinhaltet
     **/
    public boolean containsWMAtIndex( WidgetModel wm, int i, int k ) {
        if ( i<0 )
            return false;

        switch ( k ) {
            case 1:
                return ((PMConnectionVector)get( i )).ListOfDependents1.contains( wm );
            case 2:
                return ((PMConnectionVector)get( i )).ListOfDependents2.contains( wm );
            case 3:
                return ((PMConnectionVector)get( i )).ListOfDependents3.contains( wm );
            case 4:
                return ((PMConnectionVector)get( i )).ListOfDependents4.contains( wm );
        }
        return false;
    }

    /**
     * Schreibt die Liste der Verbindungen von Widgets in den ListVector;
     * Fuer jedes Widget, von dem eine Verbindung ausgeht, wird ein PMConnectionVector erzeugt,
     * der als wm das WidgetModel und als Vector die Widgets seiner Verbindungsentpunkte enthaelt.
     **/
    public void build( Document doc ) {
        int j = 0;
        Iterator i = doc.getIterator();
        while ( i.hasNext() ) {
            String key = (String)i.next();
            Model m = doc.get( key );
            if ( !(m instanceof WidgetModel) )
                continue;
            WidgetModel wm = (WidgetModel)doc.get( key );
            if ( WidgetFactory.getPrototype( wm.getClassName() ) instanceof ConnectionWidget ) {
                /*
                 * Das WidgetModel herausbekommen, von dem der Pfeil ausgeht und
                 * das To-WidgetModel in die Liste des FromWidgetModel einzutragen
                 */
                String from = wm.getString( "from" );
                String fromWidgetKey = from.substring( 0, from.indexOf( "@" ) );
                WidgetModel wmFrom = (WidgetModel)doc.get( fromWidgetKey );
                if ( wmFrom!=null ) {
                    if ( containsWM( wmFrom ) ) {
                        j = indexOfWM( wmFrom );
                    } else {
                        //  Wenn nein dann dazufuegen
                        PMConnectionVector cv = new PMConnectionVector( wmFrom );
                        addElement( cv );
                        j = indexOfWM( wmFrom );
                    }
                }
                String to = wm.getString( "to" );
                String toWidgetKey = to.substring( 0, to.indexOf( "@" ) );
                WidgetModel wmTo = (WidgetModel)doc.get( toWidgetKey );
                if ( wmTo!=null )
                    addToModelAtIndex( wmTo, j );
            }
        }
    }

    /**
     * Erzeugt die WidgetListe1
     **/
    private void buildList1( WidgetModel wm, int i ) {
        // fuer alle von FunktionsgroessenSymbol ausgehenden Pfeile Pfeile P
        int j = indexOfWM( wm );
        if ( j>-1 ) {
            Vector v = ((PMConnectionVector)get( j )).ToCV;
            for ( int a = 0; a<v.size(); a++ ) {
                //P.Zielsymbol schon in Liste 1?
                WidgetModel wmTo = (WidgetModel)v.get( a );
                if ( !(((PMConnectionVector)get( i )).ListOfDependents1).contains( wmTo ) ) {
                    //nein dann	P.Zielsymbol Funktionsgroesse?
                    if ( WidgetFactory.getPrototype( wmTo.getClassName() ) instanceof PMFunctionWidget ) {
                        //ja, dann fuege P.Zielsymbol in Liste 1 ein!
                        (((PMConnectionVector)get( i )).ListOfDependents1).add( wmTo );
                        //Rekursiv fuer (P.Zielsymbol)
                        buildList1( wmTo, i );
                    }
                }
            }
        }
    }

    /**
     * Erzeugt die WidgetListe2
     **/
    private void buildList2 (WidgetModel wm, int i) {
        //fuer alle von FunktionsgroessenSymbol ausgehenden Pfeile Pfeile P
        int j = indexOfWM( wm );
        if ( j>-1 ) {
            Vector v = ((PMConnectionVector)get( j )).ToCV;
            for ( int a = 0; a<v.size(); a++ ) {
                //P.Zielsymbol schon in Liste 1?
                WidgetModel wmTo = (WidgetModel)v.get( a );
                if ( !(((PMConnectionVector)get( i )).ListOfDependents2).contains( wmTo ) ) {
                    //nein dann	P.Zielsymbol Funktionsgr��e?
                    if ( (WidgetFactory.getPrototype( wmTo.getClassName() ) instanceof PMFunctionWidget)
                         || (WidgetFactory.getPrototype( wmTo.getClassName() ) instanceof PMAdoptWidget) ) {
                        //ja, dann fuege P.Zielsymbol in Liste 1 ein!
                        (((PMConnectionVector)get( i )).ListOfDependents2).add( wmTo );
                        //Rekursiv fuer (P.Zielsymbol)
                        buildList2( wmTo, i );
                    }
                }
            }
        }
    }

    /**
     * Erzeugt die WidgetListe3
     **/
    private void buildList3 (WidgetModel wm, boolean b,int i) {
        //fuer alle von FunktionsgroessenSymbol ausgehenden Pfeile Pfeile P
        int j = indexOfWM( wm );
        if ( j>-1 ) {
            Vector v = ((PMConnectionVector)get( j )).ToCV;
            for ( int a = 0; a<v.size(); a++ ) {
                //P.Zielsymbol schon in Liste 1?
                WidgetModel wmTo = (WidgetModel)v.get( a );
                if ( !(((PMConnectionVector)get( i )).ListOfDependents3).contains( wmTo ) ) {
                    if ( WidgetFactory.getPrototype( wmTo.getClassName() ) instanceof PMFunctionWidget ) {
                        //ja, dann fuege P.Zielsymbol in Liste 3 ein und b auf false!
                        (((PMConnectionVector)get( i )).ListOfDependents3).add( wmTo );
                        //Rekursiv fuer (P.Zielsymbol)
                        buildList3( wmTo, false, i );
                    } else {
                        if ( WidgetFactory.getPrototype( wmTo.getClassName() ) instanceof PMAdoptWidget ) {
                            //ja, dann fuege P.Zielsymbol in Liste 3 ein und b auf false!
                            (((PMConnectionVector)get( i )).ListOfDependents3).add( wmTo );
                            //Rekursiv f�r (P.Zielsymbol)
                            buildList3( wmTo, true, i );
                        } else {
                            if ( (WidgetFactory.getPrototype( wmTo.getClassName() ) instanceof PMCumulateWidget ) && b ) {
                                //ja, dann fuege P.Zielsymbol in Liste 3 ein und b auf false!
                                (((PMConnectionVector)get( i )).ListOfDependents3).add( wmTo );
                                //Rekursiv fuer (P.Zielsymbol)
                                buildList3( wmTo, false, i );
                            }
                        }
                    }
                }
            }
        }
    }

    /**
     * Erzeugt die WidgetListe4
     **/
    private void buildList4( WidgetModel wm, int i ) {
        //f�r alle von Ver�nderungsgroessenSymbol ausgehenden Pfeile P
        int j = indexOfWM( wm );
        if ( j>-1 ) {
            Vector v = ((PMConnectionVector)get( j )).ToCV;
            for ( int a = 0; a<v.size(); a++ ) {
                //P.Zielsymbol schon in Liste 1?
                WidgetModel wmTo = (WidgetModel)v.get( a );
                if ( !(((PMConnectionVector)get( i )).ListOfDependents4).contains( wmTo ) ) {
                    //ja, dann fuege P.Zielsymbol in Liste 4 ein!
                    (((PMConnectionVector)get( i )).ListOfDependents4).add( wmTo );
                    //Rekursiv fuer (P.Zielsymbol)
                    buildList4( wmTo, i );
                }
            }
        }
    }

    public Point buildLists () {
        Point p = new Point( 0, 0 );
        //Liste1 Erstellen (nur Funktionsgroessen)
        for ( int a = 0; a<size(); a++ ) {
            WidgetModel wm = ((PMConnectionVector)get( a )).getWM();
            if ( WidgetFactory.getPrototype( wm.getClassName() ) instanceof PMFunctionWidget ) {
                int i = indexOfWM( wm );
                buildList1( wm, i );
            }
        }

        //Zirkelbezuege �berpruefen
        for ( int a = 0; a<size(); a++ ) {
            PMConnectionVector cv = (PMConnectionVector)get( a );
            if ( (cv.ListOfDependents1).size() > 0 ) {
                if ( (cv.ListOfDependents1).indexOf( cv.getWM() )>-1 ) {
                    System.out.println( "Zirkelschluss bei "+((WidgetModel)(cv.getWM())).getName() );
                    p.x += 1;
                }
            }
        }

        if ( p.x==0 ) {
            //Liste2 erstellen ( Funktionsgroessen und Wertuebernahmen)
            for ( int a = 0; a<size(); a++ ) {
                WidgetModel wm = ((PMConnectionVector)get( a )).getWM();
                if ( WidgetFactory.getPrototype( wm.getClassName() ) instanceof PMFunctionWidget ) {
                    int i = indexOfWM( wm );
                    buildList2( wm, i );
                }
            }
            //Liste3 erstellen ( Funktionsgroessen und Wertuebernahmen, Sammelgroessen)
            for ( int a = 0; a<size(); a++ ) {
                WidgetModel wm = ((PMConnectionVector)get( a )).getWM();
                if ( WidgetFactory.getPrototype( wm.getClassName() ) instanceof PMFunctionWidget ) {
                    int i = indexOfWM( wm );
                    buildList3( wm, false, i );
                }
            }
        }

        //Liste4 erstellen ( Veraenderungsgroessen)
        for ( int a = 0; a<size(); a++ ) {
            WidgetModel wm = ((PMConnectionVector)get( a )).getWM();
            if ( WidgetFactory.getPrototype( wm.getClassName() ) instanceof PMVariationWidget ) {
                int i = indexOfWM( wm );
                buildList4( wm, i );
            }
        }

        //Zeitkonsistenz ueberpruefen
        for ( int a = 0; a<size(); a++ ) {
            PMConnectionVector cv = (PMConnectionVector)get( a );
            if ( (cv.ListOfDependents4).size()>0 ) {
                if ( (cv.ToCV).indexOf( cv.getWM() )>-1 ) {
                    p.y += 1;
                }
            }
        }

        return p;
    }
}
