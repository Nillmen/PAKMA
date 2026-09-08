package de.uniwuerzburg.physik.pakma.pme;

import java.util.*;


import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;


public class PMWidgetModelsVector extends Vector {
    public PMWidgetModelsVector() {
        super();
    }

    public PMWidgetModelsVector( Document doc ) {
        build( doc );
    }

    public void build( Document doc ) {
        clear();
        Iterator i = doc.getIterator();
        WidgetModel tempWM = (WidgetModel)doc.get( SettingsModel.MODEL_SETTINGS );
        if ( tempWM == null ) {
            doc.put( tempWM = new SettingsModel( doc ) );
        }
        String s = tempWM.getString ( SettingsModel.ATTR_IMPLICIT_VARIABLE );

        addElement( s );
        addElement( "d"+s );
        while ( i.hasNext() ) {
            String key = (String)i.next();
            Model m = doc.get( key );
            if ( !(m instanceof WidgetModel) )
                continue;
            WidgetModel wm = (WidgetModel)m;
            if ( WidgetFactory.getPrototype( wm.getClassName() ) instanceof PMWidget ) {
                addElement( wm.getDisplayName() );
                // System.out.println (wm.getDisplayName());
            }
        }
    }
}
