//
//  DashedVectorSheet.java
//  jpakma
//
//  Created by Stefan Schoenberger on Thu Nov 06 2003.
//  Copyright (c) 2003 Stefan Schoenberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.dlg;

import javax.swing.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;

public class DashedVectorSheet extends PropertyDialogSheetIA
{
    protected DashedLinePane dashPane;
    protected JLabel lWidth = new JLabel( LT( "Width" )+":  " );
    protected JCheckBox cbAllDashed = new JCheckBox( LT( "Dashed head/foot" ) );
    protected ColorPane cpLine = null;
    protected JTextField tWidth = new JTextField( 4 );
    protected final static String dashAttr = VectorWidget.ATTR_LINE_DASHES;
    protected final static String widthAttr = VectorWidget.ATTR_LINE_WIDTH;
    
    public DashedVectorSheet( PropertyDialog owner, String title ) {
        super( owner, title );

        setLayout( new TableLayout( "f", 15 ) );
        dashPane = new DashedLinePane( dashAttr );
        add( dashPane );
        
        JPanel p = new JPanel( new LineLayout() );
        p.add( lWidth, LineLayout.FIXED );
        p.add( tWidth, LineLayout.FILL );
        add( p );
        
        add( cbAllDashed );
    }

    public JComponent getStandardInputTarget() {
        return dashPane.getStandardInputTarget();
    }

    public void loadProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        dashPane.loadProperties( model );
        
        int w = wm.getInt( widthAttr, 1 );
        tWidth.setText( String.valueOf( w ) );

        cbAllDashed.setSelected( wm.getBoolean( VectorWidget.ATTR_ALL_DASHED, false ) );
    }

    public void saveProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        
        dashPane.saveProperties( model );

        String t = tWidth.getText().trim();
        int w;
        try {
            w = Integer.parseInt( t );
        } catch ( Exception e ) {
            w = 1;
        }
        wm.setInt( widthAttr, w );
        
        wm.setBoolean( VectorWidget.ATTR_ALL_DASHED, cbAllDashed.isSelected() );
    }

    protected int intFromField( JTextField tf, int def ) {
        try {
            return Integer.parseInt( tf.getText() );
        } catch ( Exception e ) {
        }
        return def;
    }

}
