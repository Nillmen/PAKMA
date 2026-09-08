//
//  DashedLineSheet.java
//  jpakma
//
//  Created by Stefan Schoenberger on Wed Nov 05 2003.
//  Copyright (c) 2003 Stefan Schoenberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;

public class DashedLineSheet extends PropertyDialogSheetIA
{
    protected JLabel lWidth = new JLabel( LT( "Width" )+":  " );
    protected DashedLinePane dashPane;
    protected ColorPane cpLine = null;

    protected JTextField tWidth = new JTextField( 4 );
    protected JTextField tColorR = new JTextField( 4 );
    protected JTextField tColorG = new JTextField( 4 );
    protected JTextField tColorB = new JTextField( 4 );
    protected JTextField tColorA = new JTextField( 4 );
    
    protected String dashAttr = VectorWidget.ATTR_LINE_DASHES;
    protected String widthAttr = null;
    protected String colorAttr = null;
  
    public DashedLineSheet( PropertyDialog owner, String title,
                            String dashAttr, String widthAttr, String colorAttr ) {
        super( owner, title );
        if ( dashAttr!=null )
            this.dashAttr = dashAttr;
        this.widthAttr = widthAttr;
        this.colorAttr = colorAttr;

        setLayout( new TableLayout( "f", 15 ) );
        
        dashPane = new DashedLinePane( dashAttr, LT( "Pattern" ) );
        add( dashPane );
        
        if ( widthAttr!=null || colorAttr!=null ) {
            JPanel sub = createSubPanel( LT( "Line" ) );
            sub.setLayout( new TableLayout( "f", 15 ) );
            if ( widthAttr!=null ) {
                JPanel p = new JPanel( new LineLayout() );
                p.add( lWidth, LineLayout.FIXED );
                p.add( tWidth, LineLayout.FILL );
                sub.add( p );
            }
            if ( colorAttr!=null ) {
                sub.add( cpLine = new ColorPane( "Line color",
                                                 tColorR, tColorG, tColorB, tColorA,
                                                 Color.black ), LineLayout.FILL );
            }                
            add( sub );
        }
    }

    public JComponent getStandardInputTarget() {
        return dashPane.getStandardInputTarget();
    }

    public void loadProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        
        dashPane.loadProperties( model );
        
        if ( widthAttr!=null ) {
            int w = wm.getInt( widthAttr, 1 );
            tWidth.setText( String.valueOf( w ) );
        }

        if ( colorAttr!=null ) {
            Color color = wm.getColor( colorAttr );
            tColorR.setText( String.valueOf( color.getRed() ) );
            tColorG.setText( String.valueOf( color.getGreen() ) );
            tColorB.setText( String.valueOf( color.getBlue() ) );
            tColorA.setText( String.valueOf( color.getAlpha() ) );
            cpLine.update();
        }
    }

    public void saveProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        
        dashPane.saveProperties( model );

        if ( widthAttr!=null ) {
            String t = tWidth.getText().trim();
            int w;
            try {
                w = Integer.parseInt( t );
            } catch ( Exception e ) {
                w = 1;
            }
            wm.setInt( widthAttr, w );
        }
        
        if ( colorAttr!=null ) {
            int r = intFromField( tColorR, 0 );
            int g = intFromField( tColorG, 0 );
            int b = intFromField( tColorB, 0 );
            int a = intFromField( tColorA, 255 );
            wm.setColor( colorAttr, new Color( r, g, b, a ) );
        }
    }

    protected int intFromField( JTextField tf, int def ) {
        try {
            return Integer.parseInt( tf.getText() );
        } catch ( Exception e ) {
        }
        return def;
    }
}

