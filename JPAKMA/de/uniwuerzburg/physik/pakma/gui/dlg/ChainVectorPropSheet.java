//
//  ChainVectorPropSheet.java
//  jpakma
//
//  Created by Stefan Schoenberger on Fri May 16 2003.
//  Copyright (c) 2003 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.*;
import java.awt.event.*;
import java.awt.geom.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;

/**
 *
 * Eigenschaftsdialog-Seite mit den den allgemeinen Parametern des
 * MultiVectorWidgets.
 *
 **/

public class ChainVectorPropSheet extends MultiVectorSheetBase {
    protected JTextField tfPosX = new JTextField( 15 );
    protected JTextField tfPosY = new JTextField( 15 );
    protected JCheckBox cbRelative = new JCheckBox( LT( "Relative angles" ) );
    protected JCheckBox cbArrowhead = new JCheckBox( LT( "Pointed arrows" ) );
    protected JCheckBox cbSumVector = new JCheckBox( LT( "Sum vector" ) );
    protected JTextField tfColorR = new JTextField( 10 );
    protected JTextField tfColorG = new JTextField( 10 );
    protected JTextField tfColorB = new JTextField( 10 );
    protected JTextField tfColorA = new JTextField( 10 );
    protected JTextField tfSumColorR = new JTextField( 10 );
    protected JTextField tfSumColorG = new JTextField( 10 );
    protected JTextField tfSumColorB = new JTextField( 10 );
    protected JTextField tfSumColorA = new JTextField( 10 );
    protected JTextField tfCount = new JTextField( 10 );
    protected JTextField tfWeight = new JTextField( 10 );
    protected JTextField tfLength = new JTextField( 10 );
    protected JTextField tfAngle = new JTextField( 10 );

    protected ColorPane cpVector = null;
    protected ColorPane cpSum = null;
    
    protected Color color = null;
    protected Color sumColor = null;

    protected WidgetModel savedModel = null;

    public ChainVectorPropSheet( PropertyDialog owner, String title ) {
        super( owner, title );
        setLayout( new TableLayout( "f", 10 ) );

        JPanel p = createSubPanel( LT( "Position" ) );
        p.setLayout( new TableLayout( "lflf", 5 ) );
        p.add( new JLabel( "x: " ) );
        p.add( tfPosX );
        p.add( new JLabel( "  y: " ) );
        p.add( tfPosY );
        add( p );

        JPanel sub = new JPanel( new LineLayout() );
        p = createSubPanel( LT( "Options" ) );
        p.setLayout( new TableLayout( "f", 5 ) );
        p.add( cbRelative );
        p.add( cbSumVector );
        p.add( cbArrowhead );
        sub.add( p, LineLayout.FILL );
        p = createSubPanel( LT( "Vectors setup" ) );
        p.setLayout( new TableLayout( "lf", 5 ) );
        p.add( new JLabel( LT( "Count: " ) ) );
        p.add( tfCount );
        p.add( new JLabel( LT( "Length: " ) ) );
        p.add( tfLength );
        p.add( new JLabel( LT( "Angle: " ) ) );
        p.add( tfAngle );
        p.add( new JLabel( LT( "Weight: " ) ) );
        p.add( tfWeight );
        sub.add( p, LineLayout.FILL );
        add( sub );

        sub = new JPanel( new LineLayout() );        
        sub.add( cpVector = new ColorPane( "Vector color",
                                           tfColorR, tfColorG, tfColorB, tfColorA,
                                           color ), LineLayout.FILL );
        sub.add( cpSum = new ColorPane( "Sum vector color",
                                        tfSumColorR, tfSumColorG, tfSumColorB, tfSumColorA,
                                        sumColor ), LineLayout.FILL );
        add( sub );

        // Fieser Trick:
        // Damit das andere Sheet mitbekommt, wenn sich die "count"-Eigenschaft
        // ändert, wird dieser Wert versteckt in das Model geschrieben.
        tfCount.addFocusListener( new FocusAdapter() {
            public void focusLost( FocusEvent ev ) {
                if ( savedModel!=null )
                    savedModel.setInt( WidgetModel.TEMP_PREFIX+MultiVectorWidget.ATTR_COUNT,
                                       getCount() );
            } } );        
    }

    protected int getCount() {
        try {
            return Integer.parseInt( tfCount.getText() );
        } catch ( NumberFormatException e ) {
        }
        return 0;
    }
    
    public JComponent getStandardInputTarget() {
        return tfPosX;
    }

    public void loadProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        
        Point2D pos = getPos( wm );
        
        CoordinateTransform ct = new CoordinateTransform( wm );
        pos = ct.transformFromScreen( pos );

        tfPosX.setText( loadDouble( wm, ChainVectorWidget.ATTR_POS_X, pos.getX() ) );
        tfPosY.setText( loadDouble( wm, ChainVectorWidget.ATTR_POS_Y, pos.getY() ) );
        color = wm.getColor( WidgetModel.ATTR_COLOR );
        tfColorR.setText( loadColor( wm, "r", color.getRed() ) );
        tfColorG.setText( loadColor( wm, "g", color.getGreen() ) );
        tfColorB.setText( loadColor( wm, "b", color.getBlue() ) );
        tfColorA.setText( loadColor( wm, "a", color.getAlpha() ) );
        sumColor = wm.getColor( ChainVectorWidget.ATTR_SUM_COLOR );
        tfSumColorR.setText( loadColor( wm, "rSum", sumColor.getRed() ) );
        tfSumColorG.setText( loadColor( wm, "gSum", sumColor.getGreen() ) );
        tfSumColorB.setText( loadColor( wm, "bSum", sumColor.getBlue() ) );
        tfSumColorA.setText( loadColor( wm, "aSum", sumColor.getAlpha() ) );
        // ATTR_REL_ANGLES wurde durch ATTR_RELATIVE ersetzt...
        boolean rel = wm.getBoolean( ChainVectorWidget.ATTR_REL_ANGLES );
        cbRelative.setSelected( wm.getBoolean( ChainVectorWidget.ATTR_RELATIVE, rel ) );
        cbSumVector.setSelected( wm.getBoolean( ChainVectorWidget.ATTR_SUM_VECTOR ) );
        cbArrowhead.setSelected( wm.getBoolean( MultiVectorWidget.ATTR_STYLE, true ) );
        tfCount.setText( loadInt( wm, ChainVectorWidget.ATTR_COUNT ) );
        tfWeight.setText( loadInt( wm, ChainVectorWidget.ATTR_WEIGHT ) );
        tfLength.setText( loadDouble( wm, ChainVectorWidget.PREFIX_LENGTH ) );
        tfAngle.setText( loadDouble( wm, ChainVectorWidget.PREFIX_ANGLE ) );

        savedModel = wm;
        cpVector.update();
        cpSum.update();
    }

    protected Point2D getPos( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        return new Point2D.Double( wm.getDouble( ChainVectorWidget.ATTR_POS_X ),
                                   wm.getDouble( ChainVectorWidget.ATTR_POS_Y ) );
    }

    public void saveProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        double xPos, yPos;
        
        wm.beginTransaction();
        xPos = saveDouble( wm, ChainVectorWidget.ATTR_POS_X, tfPosX.getText(), false );
        yPos = saveDouble( wm, ChainVectorWidget.ATTR_POS_Y, tfPosY.getText(), false );
        int r = saveColor( wm, "r", tfColorR.getText(), color.getRed() );
        int g = saveColor( wm, "g", tfColorG.getText(), color.getGreen() );
        int b = saveColor( wm, "b", tfColorB.getText(), color.getBlue() );
        int a = saveColor( wm, "a", tfColorA.getText(), color.getAlpha() );
        wm.setColor( WidgetModel.ATTR_COLOR, new Color( r, g, b, a ) );
        r = saveColor( wm, "rSum", tfSumColorR.getText(), sumColor.getRed() );
        g = saveColor( wm, "gSum", tfSumColorG.getText(), sumColor.getGreen() );
        b = saveColor( wm, "bSum", tfSumColorB.getText(), sumColor.getBlue() );
        a = saveColor( wm, "aSum", tfSumColorA.getText(), sumColor.getAlpha() );
        wm.setColor( ChainVectorWidget.ATTR_SUM_COLOR, new Color( r, g, b, a ) );
        // ATTR_REL_ANGLES wurde durch ATTR_RELATIVE ersetzt...
        wm.remove( ChainVectorWidget.ATTR_REL_ANGLES );
        wm.setBoolean( ChainVectorWidget.ATTR_RELATIVE, cbRelative.isSelected() );
        wm.setBoolean( ChainVectorWidget.ATTR_SUM_VECTOR, cbSumVector.isSelected() );
        wm.setBoolean( ChainVectorWidget.ATTR_STYLE, cbArrowhead.isSelected() );
        saveInt( wm, ChainVectorWidget.ATTR_COUNT, tfCount.getText() );
        saveInt( wm, ChainVectorWidget.ATTR_WEIGHT, tfWeight.getText() );
        saveDouble( wm, ChainVectorWidget.PREFIX_ANGLE, tfAngle.getText() );
        saveDouble( wm, ChainVectorWidget.PREFIX_LENGTH, tfLength.getText() );
        wm.endTransaction();

        Command cmd = new MoveChainVectorCommand( wm, new Point2D.Double( xPos, yPos ) );
        cmd.execute( null );

        savedModel = null;
    }
}
