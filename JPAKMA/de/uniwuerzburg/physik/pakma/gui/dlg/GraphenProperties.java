package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.BorderLayout;
import java.awt.Color;
import java.awt.Container;
import java.awt.GridBagLayout;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.awt.event.FocusAdapter;
import java.awt.event.FocusEvent;
import java.awt.event.MouseAdapter;
import java.awt.event.MouseEvent;
import java.awt.event.WindowAdapter;
import java.awt.event.WindowEvent;
import java.util.Vector;
import javax.swing.JButton;
import javax.swing.JCheckBox;
import javax.swing.JColorChooser;
import javax.swing.JComboBox;
import javax.swing.JComponent;
import javax.swing.JDialog;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.JTextField;
import javax.swing.border.TitledBorder;
import javax.swing.text.JTextComponent;

import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.pme.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.util.*;
import de.uniwuerzburg.physik.pakma.gui.widget.graphwidget.*;

public class GraphenProperties extends JDialog implements InputAssistanceUser
{
    public final static String ATTR_TERM_XFUNC = new String( "termxfunc" );
    public final static String ATTR_TERM_YFUNC = new String( "termyfunc" );
	
    private JLabel lName = new JLabel( LT( "Name" ) );
    private JLabel lSkalenListe = new JLabel( LT( "Attached Scale" ) );
    private JLabel lFunktionX = new JLabel( LT( "Function" ) + " x" );
    private JLabel lFunktionY = new JLabel( LT( "Function" ) + " y" );
    private JLabel lPunktForm = new JLabel( LT( "Dot shape" ) );
    private JLabel lPunktFarbe = new JLabel( LT( "Dot color" ) );
    private JLabel lPunktGroesse = new JLabel( LT( "Dot size" ) );
    private JLabel lLinienFarbe = new JLabel( LT( "Line color" ) );
    private JLabel lLinienBreite = new JLabel( LT( "Line width" ) );

    private JTextField tName = new JTextField();
    private JTextField tFunktionX = new JTextField();
    private JTextField tFunktionY = new JTextField();
    private JTextField tPunktGroesse = new JTextField( 3 );
    private JTextField tLinienBreite = new JTextField( 3 );

    private JComboBox cSkalenListe;
    private JComboBox cPunktForm = new JComboBox( CurvePainter.getShapeDescriptions() );

    private JPanel pPunktFarbe = new JPanel();
    private JPanel pLinienFarbe = new JPanel();

    private JCheckBox cLinienZeigen = new JCheckBox( LT( "Show lines" ) );

    private JButton bInputAss = new JButton( LT( "Input assistance for" ) + " " + LT( "Function" ) );
    private JFrame fInputAss = null;
    private DashedLinePane dashes = null;

    JTextComponent inputTarget = null;
	
    private final PropertyDialogSheet parent;
    private String modelID;
    private Model model;

    public GraphenProperties( PropertyDialogSheet par, String curveID ) {
        super();
        parent = par;
        this.modelID = curveID;
        this.model = parent.getOwner().getModel();
        setTitle(LT( "Properties of graph" ));

        // Skalenliste initialisieren
        Vector vSkalaName = new Vector();
        Vector v = ((GraphenPlotterSheet)parent).getSkalaName();
        vSkalaName.add( LT( "idle" ) );
        vSkalaName.addAll( v );
        cSkalenListe = new JComboBox( vSkalaName );

        Container c = getContentPane();
        c.setLayout( new BorderLayout() );

        JPanel buttons = new JPanel();
        JButton b = new JButton( LT( "Cancel" ) );
        b.addActionListener( new ActionListener() {
            public void actionPerformed( ActionEvent e ) {
                dispose();
            }} );
        buttons.add( b );
        b = new JButton( LT( "Ok" ) );
        b.addActionListener( new ActionListener() {
            public void actionPerformed( ActionEvent e ) {
                saveProperties(model);
                dispose();
            }} );
        buttons.add( b );		
        JPanel p = new JPanel( new TableLayout( "f" ) );
        p.add( buttons );
        c.add( p, BorderLayout.SOUTH );

        // Listener hinzufuegen
        // Beim Schlie�en des Dialogs auch evtl. offene Eingabehilfe schliessen
        addWindowListener(new WindowAdapter(){
            // Wenn dispose() aufgerufen wird
            public void windowClosed(WindowEvent e){
                disposeInputAssistance();
            }
            // Wenn Dialog ueber Fensterleiste geschlossen wird
            public void windowClosing(WindowEvent e){
                disposeInputAssistance();
            }});
        pPunktFarbe.addMouseListener( new MouseAdapter(){
            public void mouseClicked( MouseEvent e ){
                Color c = JColorChooser.showDialog( null, 
                                                    LT( "Choose dot color" ), 
                                                    pPunktFarbe.getBackground() );
                pPunktFarbe.setBackground( c );
            }});
        pLinienFarbe.addMouseListener( new MouseAdapter(){
            public void mouseClicked( MouseEvent e ){
                Color c = JColorChooser.showDialog( null,
                                                    LT( "Choose line color" ),
                                                    pLinienFarbe.getBackground() );
                pLinienFarbe.setBackground( c );
            }});
        bInputAss.addActionListener( new ActionListener() {
            public void actionPerformed (ActionEvent e){
                try {
                    if ( fInputAss.isVisible() )
                        return;
                } catch ( NullPointerException n ) {
                }
                fInputAss = getInputAssistance();
                fInputAss.show();
            }});
        tFunktionX.addFocusListener( new FocusAdapter(){
            public void focusGained( FocusEvent e ){
                inputTarget = tFunktionX;
            }});
        tFunktionY.addFocusListener( new FocusAdapter(){
            public void focusGained( FocusEvent e ){
                inputTarget = tFunktionY;
            }});

        JPanel pMain = new JPanel( new TableLayout( "f" ) );
        JPanel pProp = createSubPanel( LT( "Properties" ) );
        pProp.setLayout( new TableLayout( "lf", 5 ) );
        pProp.add( lName );
        pProp.add( tName );
        pProp.add( lSkalenListe );
        pProp.add( cSkalenListe );
        pProp.add( lFunktionX );
        pProp.add( tFunktionX );
        pProp.add( lFunktionY );
        pProp.add( tFunktionY );
        pProp.add( new JPanel() );
        pProp.add( bInputAss );
        pMain.add( pProp );
        
        JPanel pPunkte = createSubPanel( LT( "Dots" ) );
        pPunkte.setLayout( new TableLayout( "lf", 5 ) );
        pPunkte.add( lPunktForm );
        pPunkte.add( cPunktForm );
        pPunkte.add( lPunktFarbe );
        pPunkte.add( pPunktFarbe );
        pPunkte.add( lPunktGroesse );
        pPunkte.add( tPunktGroesse );
        pMain.add( pPunkte );

        JPanel pLinie = createSubPanel( LT( "Line" ) );
        pLinie.setLayout( new TableLayout( "f" ) );
        pLinie.add( cLinienZeigen );
        JPanel pLineProp = new JPanel( new TableLayout( "lf", 5 ) );
        pLineProp.add( lLinienFarbe );
        pLineProp.add( pLinienFarbe );
        pLineProp.add( lLinienBreite );
        pLineProp.add( tLinienBreite );
        pLinie.add( pLineProp );
        dashes = new DashedLinePane( modelID + GraphCurve.ATTR_LINE_DASHES );
        pLinie.add( dashes );
        pMain.add( pLinie );
        
        c.add( pMain, BorderLayout.CENTER );

        pack();
        WindowUtilities.centerWindow( this );

        loadProperties( model );
    }

    public void loadProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;

        int i = wm.getInt( modelID + GraphCurve.ATTR_ATTACHED_SCALE ) + 1;  //wg. Eintrag "idle"
        if ( i >= cSkalenListe.getModel().getSize() )
            i = 0;
        cSkalenListe.setSelectedIndex( i );
        tName.setText( wm.getString( modelID + GraphCurve.ATTR_NAME ) );
        pLinienFarbe.setBackground( wm.getColor( modelID + GraphCurve.ATTR_LINES_COLOR ) );
        pPunktFarbe.setBackground( wm.getColor( modelID + GraphCurve.ATTR_POINT_COLOR ) );
        cLinienZeigen.setSelected( wm.getInt( modelID + GraphCurve.ATTR_LINES_ON ) == 1 );
        cPunktForm.setSelectedIndex( wm.getInt( modelID + GraphCurve.ATTR_POINT_SHAPE ) );
        if ( wm.contains( modelID + ATTR_TERM_XFUNC ) )
            tFunktionX.setText( wm.getString( modelID + ATTR_TERM_XFUNC ) );
        if ( wm.contains( modelID + ATTR_TERM_YFUNC ) )
            tFunktionY.setText( wm.getString( modelID + ATTR_TERM_YFUNC ) );
        if ( wm.contains( modelID + GraphCurve.ATTR_POINT_SIZE ) )
            tPunktGroesse.setText( String.valueOf( wm.getInt( modelID + GraphCurve.ATTR_POINT_SIZE ) ) );
        else
            tPunktGroesse.setText( "" );
        if ( wm.contains( modelID + GraphCurve.ATTR_LINES_WIDTH ) )
            tLinienBreite.setText( String.valueOf( wm.getDouble( modelID + GraphCurve.ATTR_LINES_WIDTH ) ) );
        else
            tLinienBreite.setText( "" );
        dashes.loadProperties( model );
    }

    public void saveProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;

        int scaleNr = cSkalenListe.getSelectedIndex() - 1;  //wg. Eintrag "idle"
        wm.beginTransaction();
        wm.setString( modelID + GraphCurve.ATTR_NAME, tName.getText() );
        wm.setInt( modelID + GraphCurve.ATTR_ATTACHED_SCALE, scaleNr );  
        wm.setColor( modelID + GraphCurve.ATTR_LINES_COLOR, pLinienFarbe.getBackground() );
        wm.setColor( modelID + GraphCurve.ATTR_POINT_COLOR, pPunktFarbe.getBackground() );
        wm.setInt( modelID + GraphCurve.ATTR_LINES_ON, cLinienZeigen.isSelected()?1:0 );
        wm.setInt( modelID + GraphCurve.ATTR_POINT_SHAPE, cPunktForm.getSelectedIndex() );
        if ( !tFunktionX.getText().equals("") )
            wm.setString( modelID + ATTR_TERM_XFUNC, tFunktionX.getText() );
        else
            wm.remove( modelID + ATTR_TERM_XFUNC );
        if ( !tFunktionY.getText().equals("") )
            wm.setString( modelID + ATTR_TERM_YFUNC, tFunktionY.getText() );
        else
            wm.remove( modelID + ATTR_TERM_YFUNC );
        //---
        //Auf Wunsch des Chefs wird bei leerem Textfeld der Skala
        //der Eintrag der Funktionsfelder der Kurve eingesetzt:
        if ( scaleNr >= 0 ) {
            String scaleID = GraphWidget.ATTR_SCALES + scaleNr + GraphWidget.INFIX;
            if ( wm.getString( scaleID + GraphScale.ATTR_TEXT_XACHSE ).equals( "" ) ) {
                wm.setString( scaleID + GraphScale.ATTR_TEXT_XACHSE,
                              wm.getString( modelID + ATTR_TERM_XFUNC ) );
            }	
            if ( wm.getString( scaleID + GraphScale.ATTR_TEXT_YACHSE ).equals( "" ) ) {
                wm.setString( scaleID + GraphScale.ATTR_TEXT_YACHSE,
                              wm.getString( modelID + ATTR_TERM_YFUNC ) );
            }
        }
        //---
        try {
            double d = Double.parseDouble( tLinienBreite.getText() );
            wm.setDouble( modelID + GraphCurve.ATTR_LINES_WIDTH, Math.abs( d ) );
        } catch ( Exception eLB ) {
            wm.remove( modelID + GraphCurve.ATTR_LINES_WIDTH );
        }
        try {
            int n = Integer.parseInt( tPunktGroesse.getText() );
            wm.setInt( modelID + GraphCurve.ATTR_POINT_SIZE, Math.abs( n ) );
        } catch ( Exception ePG ) {
            wm.remove( modelID + GraphCurve.ATTR_POINT_SIZE );
        }
        dashes.saveProperties( model );
        wm.endTransaction();

        parent.loadProperties(model);  // Aenderungen neu einlesen
    }

    public JFrame getInputAssistance() {
        Vector vEingang = new PMWidgetModelsVector( model.getDocument());
        return new InputAssistance( this, vEingang );
    }

    public void notifyOfInputString( String input ){		
        if ( inputTarget == null ) {
            JComponent comp = getStandardInputTarget();
            if ( comp instanceof JTextComponent )
                inputTarget = (JTextComponent)comp;
            else
                return;
        }
        String text = inputTarget.getText();
        // Bei keiner Markierung sind beide Werte gleich
        int ss = inputTarget.getSelectionStart();
        int se = inputTarget.getSelectionEnd();
        // Markiertes herausschneiden, falls nichts markiert, wird der Text
        // an der Caretposition getrennt
        String prefix = text.substring( 0, ss );
        String postfix = text.substring( se, text.length() );
        // Und die neue Eingabe eingefuegt
        text = prefix + input + postfix;
        inputTarget.setText( text );
        // Caret hinter die Eingabe stellen
        inputTarget.setCaretPosition( (prefix + input).length() );
        inputTarget.requestFocus();
        dashes.saveProperties( model );
    }

    public JComponent getStandardInputTarget() {
        return tFunktionX;
    }

    private void disposeInputAssistance() {
        try {
            fInputAss.dispose();
        } catch ( NullPointerException e ){
        }
    }
	
    protected final static String LT( String text ) {
        return LocalizedStrings.get( text );
    }
	
    protected JPanel createSubPanel( String text ) {
        JPanel p = new JPanel();
        p.setBorder( new TitledBorder( LT( text ) ) );
        p.setLayout( new GridBagLayout() );
        return p;
    }
}
