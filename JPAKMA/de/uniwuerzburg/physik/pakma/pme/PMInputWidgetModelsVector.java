package de.uniwuerzburg.physik.pakma.pme;

import java.util.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;


public class PMInputWidgetModelsVector extends Vector {
    public PMInputWidgetModelsVector() {
        super();
    }

    public PMInputWidgetModelsVector( WidgetModel wmOriginal ) {
        build( wmOriginal );
    }

    /**
     * Erstellt Eingangsliste f�r Tastenfeld
     **/
    public void build( WidgetModel wmOriginal ) {
        Document doc = wmOriginal.getDocument();
        clear();
        WidgetModel coreM = (WidgetModel)doc.get( SettingsModel.MODEL_SETTINGS );

        if ( coreM == null ) {
            doc.put( coreM = new SettingsModel( doc ) );
        }
        String integrator = coreM.getString( SettingsModel.ATTR_IMPLICIT_VARIABLE, "t" );

        add( integrator );
        add( "d"+integrator );
        int j=0;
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
                String to = wm.getString( "to" );
                String toWidgetKey = to.substring( 0, to.indexOf( "@" ) );
                WidgetModel wmTo = (WidgetModel)doc.get( toWidgetKey );
                if ( wmTo == wmOriginal ) {
                    // System.out.println ("original:"+wmOriginal.getDisplayName());
                    String from = wm.getString( "from" );
                    String fromWidgetKey = from.substring( 0, from.indexOf( "@" ) );
                    WidgetModel wmFrom = (WidgetModel)doc.get( fromWidgetKey );

                    if ( wmFrom!=null ) {
                        // hier unterscheidung, ob von VariationWidget dV oder V
                        if ( WidgetFactory.getPrototype( wmFrom.getClassName() ) instanceof PMVariationWidget ) {
                            if ( from.indexOf( "@out0" )<0 ) {
                                add( wmFrom.getDisplayName() );
                            } else
                                add( "d"+wmFrom.getDisplayName() );
                        } else
                            add( wmFrom.getDisplayName() );
                    }
                }
            }
        }
    }
}
