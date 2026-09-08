//
//  MultiVectorPropSheet.java
//  jpakma
//
//  Created by Stefan Schoenberger on Mon May 08 2003.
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

public class MultiVectorPropSheet extends MultiVectorSheetBase {
    protected JTextField tfFromX = new JTextField( 15 );
    protected JTextField tfFromY = new JTextField( 15 );
    protected JTextField tfToX = new JTextField( 15 );
    protected JTextField tfToY = new JTextField( 15 );
    protected JCheckBox cbRelative = new JCheckBox( LT( "Relative angles" ) );
    protected JCheckBox cbFootLine = new JCheckBox( LT( "Footline" ) );
    protected JCheckBox cbHeadLine = new JCheckBox( LT( "Headline" ) );
    protected JCheckBox cbCentered = new JCheckBox( LT( "Centered vectors" ) );
    protected JCheckBox cbArrowhead = new JCheckBox( LT( "Pointed arrows" ) );
    protected JTextField tfColorR = new JTextField( 10 );
    protected JTextField tfColorG = new JTextField( 10 );
    protected JTextField tfColorB = new JTextField( 10 );
    protected JTextField tfColorA = new JTextField( 10 );
    protected JTextField tfHeadColorR = new JTextField( 10 );
    protected JTextField tfHeadColorG = new JTextField( 10 );
    protected JTextField tfHeadColorB = new JTextField( 10 );
    protected JTextField tfHeadColorA = new JTextField( 10 );
    protected JTextField tfFootColorR = new JTextField( 10 );
    protected JTextField tfFootColorG = new JTextField( 10 );
    protected JTextField tfFootColorB = new JTextField( 10 );
    protected JTextField tfFootColorA = new JTextField( 10 );
    protected JTextField tfCount = new JTextField( 10 );
    protected JTextField tfWeight = new JTextField( 10 );
    protected JTextField tfLength = new JTextField( 10 );
    protected JTextField tfAngle = new JTextField( 10 );

    protected ColorPane cpVector = null;
    protected ColorPane cpFoot = null;
    protected ColorPane cpHead = null;
    
    protected Color color = null;
    protected Color footColor = null;
    protected Color headColor = null;

    protected WidgetModel savedModel = null;

    public MultiVectorPropSheet( PropertyDialog owner, String title ) {
        super( owner, title );
        setLayout( new TableLayout( "f", 10 ) );

        JPanel p = createSubPanel( LT( "Position" ) );
        p.setLayout( new TableLayout( "lflf", 5 ) );
        p.add( new JLabel( "x1: " ) );
        p.add( tfFromX );
        p.add( new JLabel( "  y1: " ) );
        p.add( tfFromY );
        p.add( new JLabel( "x2: " ) );
        p.add( tfToX );
        p.add( new JLabel( "  y2: " ) );
        p.add( tfToY );
        add( p );

        JPanel sub = new JPanel( new LineLayout() );
        p = createSubPanel( LT( "Options" ) );
        p.setLayout( new TableLayout( "f", 5 ) );
        p.add( cbRelative );
        p.add( cbFootLine );
        p.add( cbHeadLine );
        p.add( cbCentered );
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
        sub.add( cpFoot = new ColorPane( "Foot color",
                                         tfFootColorR, tfFootColorG, tfFootColorB, tfFootColorA,
                                         footColor ), LineLayout.FILL );
        sub.add( cpHead = new ColorPane( "Head color",
                                         tfHeadColorR, tfHeadColorG, tfHeadColorB, tfHeadColorA,
                                         headColor ), LineLayout.FILL );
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

    public JComponent getStandardInputTarget() {
        return tfFromX;
    }

    protected int getCount() {
        try {
            return Integer.parseInt( tfCount.getText() );
        } catch ( NumberFormatException e ) {
        }
        return 0;
    }

    public void loadProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        
        Point2D from = getFrom( wm );
        Point2D to = getTo( wm );
        
        CoordinateTransform ct = new CoordinateTransform( wm );
        from = ct.transformFromScreen( from );
        to = ct.transformFromScreen( to );

        tfFromX.setText( loadDouble( wm, MultiVectorWidget.ATTR_FROM_X, from.getX() ) );
        tfFromY.setText( loadDouble( wm, MultiVectorWidget.ATTR_FROM_Y, from.getY() ) );
        tfToX.setText( loadDouble( wm, MultiVectorWidget.ATTR_TO_X, to.getX() ) );
        tfToY.setText( loadDouble( wm, MultiVectorWidget.ATTR_TO_Y, to.getY() ) );
        color = wm.getColor( WidgetModel.ATTR_COLOR );
        tfColorR.setText( loadColor( wm, "r", color.getRed() ) );
        tfColorG.setText( loadColor( wm, "g", color.getGreen() ) );
        tfColorB.setText( loadColor( wm, "b", color.getBlue() ) );
        tfColorA.setText( loadColor( wm, "a", color.getAlpha() ) );
        footColor = wm.getColor( MultiVectorWidget.ATTR_FOOT_COLOR );
        tfFootColorR.setText( loadColor( wm, "rfoot", footColor.getRed() ) );
        tfFootColorG.setText( loadColor( wm, "gfoot", footColor.getGreen() ) );
        tfFootColorB.setText( loadColor( wm, "bfoot", footColor.getBlue() ) );
        tfFootColorA.setText( loadColor( wm, "afoot", footColor.getAlpha() ) );
        headColor = wm.getColor( MultiVectorWidget.ATTR_HEAD_COLOR );
        tfHeadColorR.setText( loadColor( wm, "rhead", headColor.getRed() ) );
        tfHeadColorG.setText( loadColor( wm, "ghead", headColor.getGreen() ) );
        tfHeadColorB.setText( loadColor( wm, "bhead", headColor.getBlue() ) );
        tfHeadColorA.setText( loadColor( wm, "ahead", headColor.getAlpha() ) );
        // ATTR_REL_ANGLES wurde durch ATTR_RELATIVE ersetzt...
        boolean rel = wm.getBoolean( ChainVectorWidget.ATTR_REL_ANGLES );
        cbRelative.setSelected( wm.getBoolean( MultiVectorWidget.ATTR_RELATIVE, rel ) );
        cbFootLine.setSelected( wm.getBoolean( MultiVectorWidget.ATTR_FOOT_LINE, true ) );
        cbHeadLine.setSelected( wm.getBoolean( MultiVectorWidget.ATTR_HEAD_LINE ) );
        cbCentered.setSelected( wm.getBoolean( MultiVectorWidget.ATTR_ALIGNMENT ) );
        cbArrowhead.setSelected( wm.getBoolean( MultiVectorWidget.ATTR_STYLE, true ) );
        tfCount.setText( loadInt( wm, MultiVectorWidget.ATTR_COUNT ) );
        tfWeight.setText( loadInt( wm, MultiVectorWidget.ATTR_WEIGHT ) );
        tfLength.setText( loadDouble( wm, MultiVectorWidget.PREFIX_LENGTH ) );
        tfAngle.setText( loadDouble( wm, MultiVectorWidget.PREFIX_ANGLE ) );

        wm.setInt( WidgetModel.TEMP_PREFIX+MultiVectorWidget.ATTR_COUNT,
                   getCount() );

        cpVector.update();
        cpFoot.update();
        cpHead.update();
        savedModel = wm;
    }
    
    protected Point2D getFrom( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        return new Point2D.Double( wm.getDouble( MultiVectorWidget.ATTR_FROM_X ),
                                   wm.getDouble( MultiVectorWidget.ATTR_FROM_Y ) );
    }

    protected Point2D getTo( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        return new Point2D.Double( wm.getDouble( MultiVectorWidget.ATTR_TO_X ),
                                   wm.getDouble( MultiVectorWidget.ATTR_TO_Y ) );
    }
    
    public void saveProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        double xFrom, yFrom, xTo, yTo;
        
        wm.beginTransaction();
        xFrom = saveDouble( wm, MultiVectorWidget.ATTR_FROM_X, tfFromX.getText(), false );
        yFrom = saveDouble( wm, MultiVectorWidget.ATTR_FROM_Y, tfFromY.getText(), false );
        xTo = saveDouble( wm, MultiVectorWidget.ATTR_TO_X, tfToX.getText(), false );
        yTo = saveDouble( wm, MultiVectorWidget.ATTR_TO_Y, tfToY.getText(), false );
        int r = saveColor( wm, "r", tfColorR.getText(), color.getRed() );
        int g = saveColor( wm, "g", tfColorG.getText(), color.getGreen() );
        int b = saveColor( wm, "b", tfColorB.getText(), color.getBlue() );
        int a = saveColor( wm, "a", tfColorA.getText(), color.getAlpha() );
        wm.setColor( WidgetModel.ATTR_COLOR, new Color( r, g, b, a ) );
        r = saveColor( wm, "rfoot", tfFootColorR.getText(), footColor.getRed() );
        g = saveColor( wm, "gfoot", tfFootColorG.getText(), footColor.getGreen() );
        b = saveColor( wm, "bfoot", tfFootColorB.getText(), footColor.getBlue() );
        a = saveColor( wm, "afoot", tfFootColorA.getText(), footColor.getAlpha() );
        wm.setColor( MultiVectorWidget.ATTR_FOOT_COLOR, new Color( r, g, b, a ) );
        r = saveColor( wm, "rhead", tfHeadColorR.getText(), headColor.getRed() );
        g = saveColor( wm, "ghead", tfHeadColorG.getText(), headColor.getGreen() );
        b = saveColor( wm, "bhead", tfHeadColorB.getText(), headColor.getBlue() );
        a = saveColor( wm, "ahead", tfHeadColorA.getText(), headColor.getAlpha() );
        wm.setColor( MultiVectorWidget.ATTR_HEAD_COLOR, new Color( r, g, b, a ) );
        // ATTR_REL_ANGLES wurde durch ATTR_RELATIVE ersetzt...
        wm.remove( MultiVectorWidget.ATTR_REL_ANGLES );
        wm.setBoolean( MultiVectorWidget.ATTR_RELATIVE, cbRelative.isSelected() );
        wm.setBoolean( MultiVectorWidget.ATTR_FOOT_LINE, cbFootLine.isSelected() );
        wm.setBoolean( MultiVectorWidget.ATTR_HEAD_LINE, cbHeadLine.isSelected() );
        wm.setBoolean( MultiVectorWidget.ATTR_ALIGNMENT, cbCentered.isSelected() );
        wm.setBoolean( MultiVectorWidget.ATTR_STYLE, cbArrowhead.isSelected() );
        saveInt( wm, MultiVectorWidget.ATTR_COUNT, tfCount.getText() );
        saveInt( wm, MultiVectorWidget.ATTR_WEIGHT, tfWeight.getText() );
        saveDouble( wm, MultiVectorWidget.PREFIX_ANGLE, tfAngle.getText() );
        saveDouble( wm, MultiVectorWidget.PREFIX_LENGTH, tfLength.getText() );
        wm.endTransaction();

        Command cmd = new ResizeMultiVectorCommand( wm,
                                                    new Point2D.Double( xFrom, yFrom ),
                                                    new Point2D.Double( xTo, yTo ) );
        cmd.execute( null );

        wm.remove( WidgetModel.TEMP_PREFIX+MultiVectorWidget.ATTR_COUNT );
        savedModel = null;
    }
}
