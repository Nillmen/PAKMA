package de.uniwuerzburg.physik.pakma.gui.dlg;
import java.awt.*;
import java.awt.event.*;
import java.awt.geom.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;


public class PinDialogSheet extends PropertyDialogSheetIA
{
    public final static String ATTR_TERM_X = new String( "xterm" );
    public final static String ATTR_TERM_Y = new String( "yterm" );
    public final static String ATTR_TERM_LENGTH = new String( "lengthterm" );
    public final static String ATTR_TERM_ANGLE = new String( "angleterm" );
  
    // Checkbox:
    protected JCheckBox cbRigid = new JCheckBox( LT( "Rigid connections" ) );

    // Alle Labels definieren
    protected JLabel lX = new JLabel( "X" );
    protected JLabel lY = new JLabel( "Y" );
    protected JLabel lWinkel = new JLabel( LT( "Angle of rotation" ) );

    // Die Textfelder definieren
    // Die Textfelder bestimmen die Breite des Dialogs
    protected JTextField tX = new JTextField( 15 );
    protected JTextField tY = new JTextField( 15 );
    protected JTextField tWinkel = new JTextField( 15 );
  
    //Radiobuttons
    protected static boolean angleIsRad = true;
    protected JRadioButton rGrad = new JRadioButton( LT( "Degrees" ) , !angleIsRad);
    protected JRadioButton rBogen = new JRadioButton( LT( "Radians" ) , angleIsRad);
    protected ButtonGroup gWinkel = new ButtonGroup();

    public PinDialogSheet( PropertyDialog owner, String title ) {
        super( owner, title );
        setLayout( new TableLayout( "f", 10 ) );

        rGrad.addActionListener( new ActionListener(){
            public void actionPerformed(ActionEvent e){
                changeAngleFormatToDeg();
            } } );
        rBogen.addActionListener( new ActionListener(){
            public void actionPerformed(ActionEvent e){
                changeAngleFormatToRad();
            } } );

        // Buttongroup zusammenbauen
        gWinkel.add( rGrad );
        gWinkel.add( rBogen );		
		
        JPanel pOrt = createSubPanel( LT( "Location" ) );
        pOrt.setLayout( new TableLayout( "lf", 10 ) );
        pOrt.add( lX );
        pOrt.add( tX );
        pOrt.add( lY );
        pOrt.add( tY );
        JPanel pWinkel = createSubPanel( LT( "Angle" ) );
        pWinkel.setLayout( new TableLayout( "lf", 10 ) );
        pWinkel.add( lWinkel );
        pWinkel.add( tWinkel );
        JPanel pRadio = createSubPanel( "Scale Unit" );
        pRadio.setLayout( new TableLayout( "fccf", 10 ) );
        pRadio.add( new JPanel() );
        pRadio.add( rGrad );
        pRadio.add( rBogen );
        pRadio.add( new JPanel() );

        // Dialog zusammenfuegen
        add( pOrt );
        add( pWinkel );
        add( pRadio );
        add( cbRigid );
    }
  
    public JComponent getStandardInputTarget() {
        return tX;
    }

    public void loadProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
		
        Point2D c = new Point2D.Double( wm.getDouble( WidgetModel.ATTR_X ),
                                        wm.getDouble( WidgetModel.ATTR_Y ) );
        c = ( new CoordinateTransform( wm ) ).transformFromScreen( c );
        tX.setText( wm.getString( ATTR_TERM_X ) );
        tY.setText( wm.getString( ATTR_TERM_Y ) );

        double angle = wm.getDouble( WidgetModel.ATTR_ANGLE ); // Bogenma� !!
        String sw = wm.getString( ATTR_TERM_ANGLE );
        if ( !angleIsRad ) {
            angle = Math.toDegrees( angle );
        }
        tWinkel.setText( sw );
        if ( tX.getText().equals( "" ) )
            tX.setText( String.valueOf( (int) c.getX() ) );
  	if ( tY.getText().equals( "" ) )
            tY.setText( String.valueOf( (int) c.getY() ) );
  	if ( tWinkel.getText().equals( "" ) )
            tWinkel.setText( String.valueOf( angle ) );
        boolean isRigid = (wm.getInt( PinWidget.ATTR_RIGID_CONNECTION ) == 1);
        cbRigid.setSelected( isRigid );
    }
    
    public void saveProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        Widget widget = WidgetFactory.getPrototype( wm );
		
        Point2D c = ( (AnimWidgetBase)widget ).getCenterFromModel( wm );
        int x;
        int y;
        double angle;
        wm.beginTransaction();
        wm.setInt( PinWidget.ATTR_RIGID_CONNECTION, cbRigid.isSelected()?1:0 );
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
            angle = Double.parseDouble( tWinkel.getText() );
            if ( !angleIsRad ) {
                angle = Math.toRadians(angle);
            }
            wm.remove( ATTR_TERM_ANGLE );
            new PinWidgetRotateCommand( wm, new Double( angle ) ).execute( null );
        } catch( NumberFormatException e ) {
            angle = wm.getDouble( PinWidget.ATTR_ANGLE );
            String s = tWinkel.getText();

            if ( !angleIsRad ) {
                s = changeStringToRad(s);
            }

            wm.setString( ATTR_TERM_ANGLE, s );
        }
        wm.endTransaction();
        Command cmd;
        cmd = new PinWidgetMoveCommand( wm, new Point( x, y ) );
        cmd.execute( null );
    }

    protected void changeAngleFormatToDeg() {
        if ( !angleIsRad )
            return;
        angleIsRad = false;
        tWinkel.setText( changeStringToDeg( tWinkel.getText() ) );
    }

    protected void changeAngleFormatToRad() {
        if ( angleIsRad )
            return;
        angleIsRad = true;
        tWinkel.setText( changeStringToRad( tWinkel.getText() ) );
    }

    protected String changeStringToDeg( String s ) {
        double winkel = 0.0;
        try {
            winkel = Double.parseDouble( s );
        } catch( NumberFormatException e ) {
            s = "("+s+")*180/PI";
            return s;
        }
        winkel = Math.toDegrees( winkel );
        return String.valueOf( winkel );
    }

    protected String changeStringToRad( String s ) {
        double winkel = 0.0;
        try {
            winkel = Double.parseDouble( s );
        } catch( NumberFormatException e ) {
            s = "("+s+")*PI/180";
            return s;
        }
        winkel = Math.toRadians( winkel );
        return String.valueOf( winkel );
    }
}
