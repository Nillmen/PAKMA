package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.geom.Point2D;

import javax.swing.JComponent;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.JTextField;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;



/**
 *
 * Ortsdialog fuer BorderWidget
 *
 **/

public class OrtSheet extends PropertyDialogSheetIA {
    public final static String ATTR_TERM_X = new String( "xterm" );
    public final static String ATTR_TERM_Y = new String( "yterm" );
    public final static String ATTR_TERM_WIDTH = new String( "widthterm" );
    public final static String ATTR_TERM_HEIGHT = new String( "heightterm" );
    public final static String ATTR_TERM_ANGLE = new String( "angleterm" );
    public final static String ATTR_TERM_SHEAR_ANGLE = new String( "shearterm" );

    // Alle Labels definieren
    protected JLabel lX = new JLabel( "X" );
    protected JLabel lY = new JLabel( "Y" );
    protected JLabel lBreite = new JLabel( LT( "Width" ) );
    protected JLabel lHoehe = new JLabel( LT( "Height" ) );

    // Die Textfelder definieren
    // Die Textfelder bestimmen die Breite des Dialogs
    protected JTextField tX = new JTextField(15);
    protected JTextField tY = new JTextField(15);
    protected JTextField tBreite = new JTextField(15);
    protected JTextField tHoehe = new JTextField(15);

    // Alle Panels erzeugen
    protected JPanel pX = new JPanel();
    protected JPanel pY = new JPanel();
    protected JPanel pBreite = new JPanel();
    protected JPanel pHoehe = new JPanel();

    public OrtSheet( PropertyDialog owner, String title ) {
        super(owner, title);
        setLayout ( new TableLayout ("f", 10));

        JPanel pOrt = createSubPanel(LT("Location"));
        pOrt.setLayout ( new TableLayout ("lf", 10));
        pOrt.add( lX );
        pOrt.add( tX );
        pOrt.add( lY );
        pOrt.add( tY );

        JPanel pDim = createSubPanel(LT("Size"));
        pDim.setLayout ( new TableLayout ("lf", 10));
        pDim.add( lBreite );
        pDim.add( tBreite );
        pDim.add( lHoehe );
        pDim.add( tHoehe );

        // Dialog zusammenf�gen
        add( pOrt );
        add( pDim );
    }

    public JComponent getStandardInputTarget() {
        return tX;
    }

    public void loadProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;

        Point2D c = getCenterFromModel( wm );
        Point2D b = getBoundsFromModel( wm );
        //---
        CoordinateTransform ct = new CoordinateTransform( wm );
        c = ct.transformFromScreen( c );
        b = ct.deltaTransformFromScreen( b );
        //---
        tX.setText( wm.getString( ATTR_TERM_X ) );
        tY.setText( wm.getString( ATTR_TERM_Y ) );
        tBreite.setText( wm.getString( ATTR_TERM_WIDTH ) );
        tHoehe.setText( wm.getString( ATTR_TERM_HEIGHT ) );
        if ( tX.getText().equals("") )
            tX.setText( String.valueOf( (int) c.getX() ) );
        if ( tY.getText().equals("") )
            tY.setText( String.valueOf( (int) c.getY() ) );
        if ( tBreite.getText().equals("") )
            tBreite.setText( String.valueOf( b.getX() ) );
        if ( tHoehe.getText().equals("") )
            tHoehe.setText( String.valueOf( b.getY() ) );
    }

    protected Point2D getCenterFromModel( WidgetModel wm ) {
        Widget widget = WidgetFactory.getPrototype( wm );
        if ( widget instanceof TransformWidgetBase ) {
            return ( (TransformWidgetBase)widget ).getCenterFromModel( wm );
        } else {
            int x = wm.getInt( WidgetModel.ATTR_X );
            int y = wm.getInt( WidgetModel.ATTR_Y );
            int w = wm.getInt( WidgetModel.ATTR_WIDTH );
            int h = wm.getInt( WidgetModel.ATTR_HEIGHT );
            return new Point2D.Double( x+w*0.5, y+h*0.5 );
        }
    }

    protected Point2D getBoundsFromModel( WidgetModel wm ) {
        Widget widget = WidgetFactory.getPrototype( wm );
        if ( widget instanceof TransformWidgetBase ) {
            return ( (TransformWidgetBase)widget ).getBoundsFromModel( wm );
        } else {
            int w = wm.getInt( WidgetModel.ATTR_WIDTH );
            int h = wm.getInt( WidgetModel.ATTR_HEIGHT );
            return new Point2D.Double( w, h );
        }
    }

    public void saveProperties( Model model ) {
        int x, y;
        double w, h;
        WidgetModel wm = (WidgetModel)model;
        Widget widget = WidgetFactory.getPrototype( wm );
        Point2D c = getCenterFromModel( wm );
        Point2D b = getBoundsFromModel( wm );
        wm.beginTransaction();
        try {
            x = Integer.parseInt( tX.getText() );
            wm.remove( ATTR_TERM_X );
        } catch( NumberFormatException e ) {
            x = (int) c.getX();
            wm.setString( ATTR_TERM_X, tX.getText() );
        }
        try {
            y = Integer.parseInt( tY.getText() );
            wm.remove( ATTR_TERM_Y );
        } catch( NumberFormatException e ) {
            y = (int) c.getY();
            wm.setString( ATTR_TERM_Y, tY.getText() );
        }
        try {
            w = Double.parseDouble( tBreite.getText() );
            wm.remove( ATTR_TERM_WIDTH );
        } catch( NumberFormatException e ) {
            w = b.getX();
            wm.setString( ATTR_TERM_WIDTH, tBreite.getText() );
        }
        try {
            h = Double.parseDouble( tHoehe.getText() );
            wm.remove( ATTR_TERM_HEIGHT );
        } catch( NumberFormatException e ) {
            h = b.getY();
            wm.setString( ATTR_TERM_HEIGHT, tHoehe.getText() );
        }
        wm.endTransaction();

        Command cmd;
        cmd = widget.getMoveCenterCommand( wm, x, y );
        if ( cmd != null )
            cmd.execute( null );
        cmd = widget.getResizeCommand( wm, w, h );
        if ( cmd != null )
            cmd.execute( null );
    }
}
