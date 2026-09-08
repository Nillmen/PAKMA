//
//  PropertyDialogProxy.java
//  jpakma
//
//  Created by Stefan Schoenberger on Fri Jan 10 2003.
//  Copyright (c) 2003 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.action;


import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;


public class PropertyDialogProxy extends ActionStrategy {
    private Widget widget;

    public PropertyDialogProxy( Widget w ) {
        widget = w;
    }

    public void actionPerformed( ActionEvent e ) {
        if ( widget!=null ) {
            PropertyDialog pd = widget.createPropertyDialog();
            if ( pd!=null )
                pd.show();
        }
    }
}
