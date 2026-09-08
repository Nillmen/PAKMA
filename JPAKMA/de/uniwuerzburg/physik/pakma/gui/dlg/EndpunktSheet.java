package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.event.*;
import java.awt.geom.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;


public class EndpunktSheet extends PropertyDialogSheetIA
{
    public final static String ATTR_TERM_X_END = new String( "xendterm" );
    public final static String ATTR_TERM_Y_END = new String( "yendterm" );
    public final static String ATTR_TERM_LENGTH = new String( "lengthterm" );
    public final static String ATTR_TERM_ANGLE = new String( "angleterm" );  

    // Alle Labels definieren
    protected JLabel lXEnde = new JLabel( "X" );
    protected JLabel lYEnde = new JLabel( "Y" );

    protected JLabel lLength = new JLabel( LT( "Length" ) );
    protected JLabel lWinkel = new JLabel( LT( "Angle of rotation" ) );

    // Die Textfelder definieren
    // Die Textfelder bestimmen die Breite des Dialogs
    protected JTextField tXEnde = new JTextField(15);
    protected JTextField tYEnde = new JTextField(15);

    protected JTextField tLength = new JTextField(15);
    protected JTextField tWinkel = new JTextField(15);
  
    //Radiobuttons
    protected static boolean angleIsRad = true;
    protected JRadioButton rGrad = new JRadioButton( LT( "Degrees" ) , !angleIsRad);
    protected JRadioButton rBogen = new JRadioButton( LT( "Radians" ) , angleIsRad);
    protected ButtonGroup gWinkel = new ButtonGroup();

    protected JRadioButton rKart = new JRadioButton( LT( "Use cartesian coordinates" ) , true);
    protected JRadioButton rPolar = new JRadioButton( LT( "Use polar coordinates" ) );
    protected ButtonGroup gKoord = new ButtonGroup();

    public EndpunktSheet( PropertyDialog owner, String title ) {
        super( owner, title );
        setLayout ( new TableLayout ("f", 10));

        rGrad.addActionListener( new ActionListener(){
            public void actionPerformed(ActionEvent e){
                changeAngleFormatToDeg();
            }});
        rBogen.addActionListener( new ActionListener(){
            public void actionPerformed(ActionEvent e){
                changeAngleFormatToRad();
            }});
        rKart.addActionListener( new ActionListener(){
            public void actionPerformed(ActionEvent e){
                lXEnde.setEnabled( true );
                tXEnde.setEnabled( true );
                lYEnde.setEnabled( true );
                tYEnde.setEnabled( true );
                lLength.setEnabled( false );
                tLength.setEnabled( false );
                lWinkel.setEnabled( false );
                tWinkel.setEnabled( false );
                rGrad.setEnabled( false );
                rBogen.setEnabled( false );
            }});
        rPolar.addActionListener( new ActionListener(){
            public void actionPerformed(ActionEvent e){
                lXEnde.setEnabled( false );
                tXEnde.setEnabled( false );
                lYEnde.setEnabled( false );
                tYEnde.setEnabled( false );
                lLength.setEnabled( true );
                tLength.setEnabled( true );
                lWinkel.setEnabled( true );
                tWinkel.setEnabled( true );
                rGrad.setEnabled( true );
                rBogen.setEnabled( true );
            }});
    
        // Buttongroups zusammenbauen
        gWinkel.add(rGrad);
        gWinkel.add(rBogen);
        gKoord.add(rKart);
        gKoord.add(rPolar);				
		
        JPanel pKart = createSubPanel(LT("Vector tip respective to cartesian coords"));
        pKart.setLayout ( new TableLayout ("lf", 10));
        pKart.add( lXEnde );
        pKart.add( tXEnde );
        pKart.add( lYEnde );
        pKart.add( tYEnde );
		
        JPanel pPolar = createSubPanel(LT("Vector tip respective to polar coords"));
        pPolar.setLayout ( new TableLayout ("lf", 10));
        pPolar.add(lLength);
        pPolar.add(tLength);
        pPolar.add(lWinkel);
        pPolar.add(tWinkel);
        pPolar.add(rGrad);
        pPolar.add(rBogen);

        // Dialog zusammenf�gen
        add(pKart);
        add(pPolar);
        add(rKart);
        add(rPolar);
    }

    public JComponent getStandardInputTarget() {
        return tXEnde;
    }

    public void loadProperties(Model model) {
        WidgetModel wm = (WidgetModel)model;

        boolean isPolarUsed = ( wm.getInt( ArrowWidget.ATTR_ISPOLARUSED ) == 1 );
        Point2D from = wm.getPoint( ArrowWidget.NAME_OF_STARTPOINT );
        Point2D to   = wm.getPoint( ArrowWidget.NAME_OF_ENDPOINT );
        Point2D polar;
        CoordinateTransform ct = new CoordinateTransform( wm );
        from = ct.transformFromScreen( from );
        to = ct.transformFromScreen( to );
        polar = CoordinateTransform.cartesianToPolar( to.getX() - from.getX(),
                                                      to.getY() - from.getY() );

        tXEnde.setText( wm.getString( ATTR_TERM_X_END ) );
        tYEnde.setText( wm.getString( ATTR_TERM_Y_END ) );
        tLength.setText( wm.getString( ATTR_TERM_LENGTH ) );
        String winkel = wm.getString( ATTR_TERM_ANGLE );
        if ( !angleIsRad ) {
            double angle = polar.getY();
            polar.setLocation(polar.getX(), Math.toDegrees(angle));
        }
        tWinkel.setText(winkel);
        if ( tXEnde.getText().equals("") )
            tXEnde.setText( String.valueOf( to.getX() ) );
        if ( tYEnde.getText().equals("") )
            tYEnde.setText( String.valueOf( to.getY() ) );
        if ( tLength.getText().equals("") )
            tLength.setText( String.valueOf( polar.getX() ) );
        if ( tWinkel.getText().equals("") )
            tWinkel.setText( String.valueOf( polar.getY() ) );

        if (isPolarUsed)
            rPolar.doClick();
        else
            rKart.doClick();
    }

    public void saveProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        Widget widget = WidgetFactory.getPrototype( wm );

        boolean isPolarUsed = ( rPolar.isSelected() );
        wm.setInt( ArrowWidget.ATTR_ISPOLARUSED, isPolarUsed?1:0 );

        Point2D from = wm.getPoint( ArrowWidget.NAME_OF_STARTPOINT );
        double xstart = from.getX();
        double ystart = from.getY();
        double xend = 0.0;
        double yend = 0.0;
        wm.beginTransaction();
        if ( isPolarUsed ) {
            Point2D to = wm.getPoint( ArrowWidget.NAME_OF_ENDPOINT );
            Point2D pt = CoordinateTransform.cartesianToPolar( to.getX() - from.getX(),
                                                               to.getY() - from.getY() );
            try {
                xend = Double.parseDouble( tLength.getText() );
                wm.remove( ATTR_TERM_LENGTH );
            }
            catch ( NumberFormatException e ) {
                xend = pt.getX();
                wm.setString( ATTR_TERM_LENGTH, tLength.getText() );
            }
            try {
                yend = Double.parseDouble( tWinkel.getText() );
                if ( !angleIsRad ) {
                    yend = Math.toRadians(yend);
                }
                wm.remove( ATTR_TERM_ANGLE );
            } catch ( NumberFormatException e ) {
                String s = tWinkel.getText();
                if (!angleIsRad){
                    s = changeStringToRad(s);
                }
                yend = pt.getY();
                wm.setString( ATTR_TERM_ANGLE, s );
            }
        } else {
            Point2D pt = wm.getPoint( ArrowWidget.NAME_OF_ENDPOINT );
            try {
                xend = Double.parseDouble( tXEnde.getText() );
                wm.remove( ATTR_TERM_X_END );
            } catch ( NumberFormatException e ) {
                xend = pt.getX();
                wm.setString( ATTR_TERM_X_END, tXEnde.getText() );
            }
            try {
                yend = Double.parseDouble( tYEnde.getText() );
                wm.remove( ATTR_TERM_Y_END );
            } catch ( NumberFormatException e ) {
                yend = pt.getY();
                wm.setString( ATTR_TERM_Y_END, tYEnde.getText() );
            }
        }

        wm.endTransaction();
        Command cmd;
        cmd = new ArrowWidgetCommand( wm, new Point2D.Double( xstart, ystart ),
                                      new Point2D.Double( xend, yend ), isPolarUsed );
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
