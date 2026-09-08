//
//  MeasleScripter.java
//  jpakma
//
//  Copyright (c) 2004 Stefan Sch�nberger. All rights reserved.
//
package de.uniwuerzburg.physik.pakma.pme;

import java.util.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;


public class MeasleScripter {
    private Document doc;
    private ModelParameters params;
    private Vector measle = new Vector();
    private Vector measle2 = new Vector();
    private Vector measle3 = new Vector();
    
    public MeasleScripter( Document doc, ModelParameters params ) {
        this.doc = doc;
        this.params = params;
        scanDocument( doc );
    }
    
    private void scanDocument( Document doc ) {
        if ( doc==null )
            return;
        Iterator it = doc.getIterator();
        while ( it.hasNext() ) {
            String key = (String)it.next();
            Model m = doc.get( key );
            if ( !(m instanceof WidgetModel) )
                continue;
            WidgetModel wm = (WidgetModel) m;
            Widget w = WidgetFactory.getPrototype( wm.getClassName() );
            if ( w != null )   {
                if ( w instanceof PMMeasureWidget ) {
                    measle3.add( wm );
                    if ( wm.getInt( PMWidget.ATTR_MEASURE_TYPE ) == 6 )
                        measle2.add( wm );
                    else
                        measle.add( wm.getDisplayName() );
                }
            }
        }
    }
    
    public void printUpdate( ScriptWriter script ) {
        if ( measle.size()>0 ) {
            StringBuffer s = new StringBuffer( 16 );
            s.append( "{ " );
            for ( int ch=0; ch<measle.size(); ch++ ) {
                if ( ch>0 )
                    s.append( ", " );
                s.append( measle.get( ch ).toString() );
            }
            s.append( " } := getMeasurement();" );
            script.addLine( s.toString() );
        }
        /*
         for ( i=0; i<measle2.size(); i++ ) {
             WidgetModel wm = (WidgetModel)measle2.get( i );
             script.addLine( wm.getDisplayName()+" := <"
                             +wm.getString( PMWidget.ATTR_GUI_ELEMENT )
                             +">.getValue();" );
         }
         */
    }
    
    public void printSetup( ScriptWriter script ) {
        if ( measle.size()>0 ) {
            script.addLine( "setupMeasurement();" );
            StringBuffer s = new StringBuffer( 64 );
            s.append( "openMeasurementChannels( " );
            for ( int ch=0; ch<measle3.size(); ch++ ) {
                WidgetModel wm = (WidgetModel)measle3.get( ch );
                String name = wm.getString( PMWidget.ATTR_MEASURE_CHANNEL, null );
                if ( name!=null ) {
                    if ( ch>0 )
                        s.append( ", " );
                    s.append( "\""+name+"\"" );
                }
            }
            s.append( " );" );
            script.addLine( s.toString() );
            script.addLine( "startMeasurement( d"+params.integrator+"*1000 );" );
        }
    }
    
    public void printTidyup( ScriptWriter script ) {
        if ( measle.size()>0 ) {
            script.addLine( "stopMeasurement();" );
            script.addLine( "tidyupMeasurement();" );
        }
    }
}
