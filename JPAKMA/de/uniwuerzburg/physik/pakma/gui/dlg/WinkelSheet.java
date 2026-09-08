package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.awt.geom.Point2D;

import javax.swing.ButtonGroup;
import javax.swing.JComponent;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.JRadioButton;
import javax.swing.JTextField;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;



/**
*
* Ortsdialog fuer BorderWidget
*
*/

public class WinkelSheet extends PropertyDialogSheetIA {
    public final static String ATTR_TERM_X = new String( "xterm" );
    public final static String ATTR_TERM_Y = new String( "yterm" );
    public final static String ATTR_TERM_WIDTH = new String( "widthterm" );
    public final static String ATTR_TERM_HEIGHT = new String( "heightterm" );
    public final static String ATTR_TERM_ANGLE = new String( "angleterm" );
    public final static String ATTR_TERM_SHEAR_ANGLE = new String( "shearterm" );

    // Alle Labels definieren
    protected JLabel lWinkel = new JLabel( LT( "Angle of rotation" ) );
    protected JLabel lScher = new JLabel( LT( "Angle of shear" ) );

    // Die Textfelder definieren
    // Die Textfelder bestimmen die Breite des Dialogs
    protected JTextField tWinkel = new JTextField(15);
    protected JTextField tScher = new JTextField(15);

    // Buttongroup
    protected ButtonGroup gWinkel = new ButtonGroup();

    // Radiobuttons
    protected static boolean angleIsRad = true;
    protected JRadioButton rGrad = new JRadioButton( LT( "Degrees" ), !angleIsRad);
    protected JRadioButton rBogen = new JRadioButton( LT( "Radians" ), angleIsRad);

    public WinkelSheet( PropertyDialog owner, String title ) {
        super(owner, title);
        setLayout ( new TableLayout ("f", 10));

        rGrad.addActionListener( new ActionListener(){
            public void actionPerformed(ActionEvent e){
                changeAngleFormatToDeg();
            }
        } );
        rBogen.addActionListener( new ActionListener(){
            public void actionPerformed(ActionEvent e){
                changeAngleFormatToRad();
            }
        } );

        // Buttongroup zusammenbauen
        gWinkel.add(rGrad);
        gWinkel.add(rBogen);

        JPanel pWinkel = createSubPanel(LT("Angle"));
        pWinkel.setLayout ( new TableLayout ("lf", 10));
        pWinkel.add(lWinkel);
        pWinkel.add(tWinkel);
        pWinkel.add(lScher);
        pWinkel.add(tScher);

        JPanel pRadio = createSubPanel("Scale Unit");
        pRadio.setLayout ( new TableLayout ("fccf", 10));
        pRadio.add(new JPanel());
        pRadio.add(rGrad);
        pRadio.add(rBogen);
        pRadio.add(new JPanel());

        // Dialog zusammenf�gen
        add(pWinkel);
        add(pRadio);
    }

    public void loadProperties(Model model) {
        WidgetModel wm = (WidgetModel)model;

        Point2D c = getCenterFromModel( wm );
        Point2D b = getBoundsFromModel( wm );
  	//---
        CoordinateTransform ct = new CoordinateTransform( wm );
  	c = ct.transformFromScreen( c );
  	b = ct.deltaTransformFromScreen( b );
  	//---
        double angle = wm.getDouble( WidgetModel.ATTR_ANGLE ); // Bogenma� !!
        double shear = wm.getDouble( TransformWidgetBase.ATTR_SHEAR_ANGLE );

        String sw = wm.getString( ATTR_TERM_ANGLE );
        String ss = wm.getString( ATTR_TERM_SHEAR_ANGLE );
        if ( !angleIsRad ) {
            angle = Math.toDegrees(angle);
            shear = Math.toDegrees(shear);
        }

        tWinkel.setText( sw );
        tScher.setText( ss );
        if ( tWinkel.getText().equals("") )
            tWinkel.setText( String.valueOf( angle ) );
  	if ( tScher.getText().equals("") )
            tScher.setText( String.valueOf( shear ) );
    }

    public JComponent getStandardInputTarget(){
        return tWinkel;
    }

    protected Point2D getCenterFromModel( WidgetModel wm ) {
        Widget widget = WidgetFactory.getPrototype( wm );
        return ( (TransformWidgetBase)widget ).getCenterFromModel( wm );
    }

    protected Point2D getBoundsFromModel( WidgetModel wm ) {
        Widget widget = WidgetFactory.getPrototype( wm );
        return ( (TransformWidgetBase)widget ).getBoundsFromModel( wm );
    }

    protected void changeAngleFormatToDeg() {
        if ( !angleIsRad )
            return;
        angleIsRad = false;
        tWinkel.setText( changeStringToDeg( tWinkel.getText() ) );
        tScher.setText( changeStringToDeg( tScher.getText() ) );
    }

    protected void changeAngleFormatToRad() {
        if ( angleIsRad )
            return;
        angleIsRad = true;
        tWinkel.setText( changeStringToRad( tWinkel.getText() ) );
        tScher.setText( changeStringToRad( tScher.getText() ) );
    }

    protected String changeStringToDeg( String s ) {
        double winkel = 0.0;
        try { winkel = Double.parseDouble( s ); }
        catch( NumberFormatException e ) {
            s = "("+s+")*180/PI";
            return s;
        }
        winkel = Math.toDegrees( winkel );
        return String.valueOf( winkel );
    }

    protected String changeStringToRad( String s ) {
        double winkel = 0.0;
        try { winkel = Double.parseDouble( s ); }
        catch( NumberFormatException e ) {
            s = "("+s+")*PI/180";
            return s;
        }
        winkel = Math.toRadians( winkel );
        return String.valueOf( winkel );
    }

    public void enableShearAngle( boolean b ) {
        lScher.setEnabled(b);
        tScher.setEnabled(b);
    }	

    public void saveProperties(Model model) {
        WidgetModel wm = (WidgetModel)model;
        Widget widget = WidgetFactory.getPrototype( wm );

        double angle;
        double shear;

        Point2D c = getCenterFromModel( wm );
        Point2D b = getBoundsFromModel( wm );
        wm.beginTransaction();
        try {
            angle = Double.parseDouble( tWinkel.getText() );
            if ( !angleIsRad ) {
                angle = Math.toRadians(angle);
            }
            wm.remove( ATTR_TERM_ANGLE );
        } catch( NumberFormatException e ) {
            angle = wm.getDouble( WidgetModel.ATTR_ANGLE );
            String s = tWinkel.getText();

            if ( !angleIsRad ) {
                s = changeStringToRad(s);
            }
            wm.setString( ATTR_TERM_ANGLE, s );
        }
        try {
            shear = Double.parseDouble( tScher.getText() );
            if ( !angleIsRad ) {
                shear = Math.toRadians(shear);
            }

            wm.remove( ATTR_TERM_SHEAR_ANGLE );
        } catch( NumberFormatException e ) {
            shear = wm.getDouble( TransformWidgetBase.ATTR_SHEAR_ANGLE );
            String s = tScher.getText();
            if ( !angleIsRad ) {
                s = changeStringToRad(s);
            }
            wm.setString( ATTR_TERM_SHEAR_ANGLE, s );
        }
        wm.endTransaction();

        Command cmd;
        cmd = widget.getRotateCommand( wm, angle );
        if ( cmd != null )
            cmd.execute( null );
        cmd = widget.getShearCommand( wm, shear );
        if ( cmd != null )
            cmd.execute( null );
    }
}
