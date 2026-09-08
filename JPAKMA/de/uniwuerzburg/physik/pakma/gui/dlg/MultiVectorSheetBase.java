//
//  MultiVectorSheetBase.java
//  jpakma
//
//  Created by Stefan Schoenberger on Mon May 16 2003.
//  Copyright (c) 2003 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.dlg;

import javax.swing.JComponent;

import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;

public class MultiVectorSheetBase extends PropertyDialogSheetIA {
    public MultiVectorSheetBase( PropertyDialog owner, String title ) {
        super( owner, title );
    }

    protected static String loadColor( WidgetModel wm, String col, int def ) {
        String attr = MultiVectorWidget.PREFIX_COLOR+col+SCRIPT_SUFFIX;
        if ( wm.contains( attr ) )
            return wm.getString( attr );
        else
            return String.valueOf( def );
    }

    protected static int saveColor( WidgetModel wm, String col, String cvalue, int def ) {
        String attr = MultiVectorWidget.PREFIX_COLOR+col+SCRIPT_SUFFIX;
        int cv = def;
        try {
            cv = Integer.parseInt( cvalue ) & 255;
            wm.remove( attr );
        } catch ( NumberFormatException e ) {
            wm.setString( attr, cvalue );
        }
        return cv;
    }

    public JComponent getStandardInputTarget() {
        return null;
    }
}
