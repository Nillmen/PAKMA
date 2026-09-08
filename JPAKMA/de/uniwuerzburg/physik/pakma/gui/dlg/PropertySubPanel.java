//
//  PropertySubPanel.java
//  jpakma
//
//  Created by Stefan Schoenberger on Thu Nov 06 2003.
//  Copyright (c) 2003 Stefan Schoenberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.dlg;

import javax.swing.*;
import javax.swing.border.*;
import de.uniwuerzburg.physik.pakma.model.Model;
import de.uniwuerzburg.physik.pakma.util.LocalizedStrings;

public abstract class PropertySubPanel extends JPanel {
    public PropertySubPanel() {
        this( null );
    }

    public PropertySubPanel( String title ) {
        if ( title!=null ) {
            setBorder( new TitledBorder( title ) );
        } else {
            setBorder( null );
        }
    }

    protected final static String LT( String text ) {
        return LocalizedStrings.get( text );
    }
    
    public abstract JComponent getStandardInputTarget();
    public abstract void loadProperties( Model model );
    public abstract void saveProperties( Model model );
}
