package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.Color;
import java.awt.GridBagConstraints;
import java.awt.GridBagLayout;
import java.awt.Insets;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.awt.event.FocusAdapter;
import java.awt.event.FocusEvent;

import javax.swing.JButton;
import javax.swing.JColorChooser;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.JTextField;

import de.uniwuerzburg.physik.pakma.model.*;

public class FarbDialog extends AbstractDialogOffspring
{
    public final static String ATTR_TERM_COLOR_R = new String( "colortermr" );
    public final static String ATTR_TERM_COLOR_G = new String( "colortermg" );
    public final static String ATTR_TERM_COLOR_B = new String( "colortermb" );
    public final static String ATTR_TERM_COLOR_ALPHA = new String( "colortermalpha" );

    // Erweitert- Buttons definieren
    private JButton erweitertButton = new JButton( LT( "Input assistance" ) );

    // ColorPicker-Button
    private JButton bColorPick = new JButton( LT( "Color picker" ) );

    // Alle Labels definieren
    private JLabel lR = new JLabel( LT( "Red" ) );
    private JLabel lG = new JLabel( LT( "Green" ) );
    private JLabel lB = new JLabel( LT( "Blue" ) );
    private JLabel lA = new JLabel( LT( "Opacity" ) );

    // Die Textfelder definieren
    // Die Textfelder bestimmen die Breite des Dialogs
    private JTextField tR = new JTextField( 15 );
    private JTextField tG = new JTextField( 15 );
    private JTextField tB = new JTextField( 15 );
    private JTextField tA = new JTextField( 15 );

    // Alle Panels erzeugen
    private JPanel pR = new JPanel();
    private JPanel pG = new JPanel();
    private JPanel pB = new JPanel();
    private JPanel pA = new JPanel();

    // Panel f�r die Eingabe
    private JPanel pFarbe = new JPanel();

    // Eingangsfarbe des Widgets
    Color color = new Color( 0, 0, 0 );

    public FarbDialog( WidgetModel model ) {
        super( model );
        setBorderTitle( LT( "Color" ) );
        color = model.getColor( WidgetModel.ATTR_COLOR );

        // FocusListener f�r Textfelder hinzuf�gen
        tR.addFocusListener( new FocusAdapter(){
            public void focusGained(FocusEvent e){
                activeTextComponent = tR;}});
        tG.addFocusListener( new FocusAdapter(){
            public void focusGained(FocusEvent e){
                activeTextComponent = tG;}});
        tB.addFocusListener( new FocusAdapter(){
            public void focusGained(FocusEvent e){
                activeTextComponent = tB;}});
        tA.addFocusListener( new FocusAdapter(){
            public void focusGained(FocusEvent e){
                activeTextComponent = tA;}});

        // ActionListener f�r Buttons hinzuf�gen
        bColorPick.addActionListener(new ActionListener(){
            public void actionPerformed(ActionEvent e){
                Color c = color;
                c = JColorChooser.showDialog(null, LT( "Choose color" ), c);
                try {
                    tR.setText((new Integer(c.getRed())).toString());
                    tG.setText((new Integer(c.getGreen())).toString());
                    tB.setText((new Integer(c.getBlue())).toString());
                    setWidgetColor(c);
                } catch(NullPointerException n){
                }
            }});

        erweitertButton.addActionListener(new ActionListener(){
            public void actionPerformed(ActionEvent e){
                fTasten.setVisible( !fTasten.isVisible() );
                pack();
            }});

        // Pane 1 zusammenf�gen
        GridBagLayout gridbag1 = new GridBagLayout();
        GridBagConstraints c1 = new GridBagConstraints();
        c1.anchor = GridBagConstraints.EAST;
        c1.gridwidth = GridBagConstraints.REMAINDER;
        pFarbe.setLayout(gridbag1);
        pR.add(lR);
        pR.add(tR);
        gridbag1.setConstraints(pR, c1);
        pG.add(lG);
        pG.add(tG);
        gridbag1.setConstraints(pG, c1);
        pB.add(lB);
        pB.add(tB);
        gridbag1.setConstraints(pB, c1);
        pA.add(lA);
        pA.add(tA);
        gridbag1.setConstraints(pA, c1);
        pFarbe.add(pR);
        pFarbe.add(pG);
        pFarbe.add(pB);
        pFarbe.add(pA);

        // Dialog zusammensetzen
        GridBagLayout gridbag3 = new GridBagLayout();
        GridBagConstraints c3 = new GridBagConstraints();
        getMainPane().setLayout(gridbag3);
        c3.gridwidth = GridBagConstraints.REMAINDER;
        c3.anchor = GridBagConstraints.WEST;
        c3.fill = GridBagConstraints.HORIZONTAL;
        gridbag3.setConstraints(pFarbe, c3);
        getMainPane().add(pFarbe);
        c3.anchor = GridBagConstraints.CENTER;
        c3.insets = new Insets(7, 0, 5, 0);
        c3.fill = GridBagConstraints.HORIZONTAL;
        gridbag3.setConstraints(bColorPick, c3);
        gridbag3.setConstraints(erweitertButton, c3);
        getMainPane().add(bColorPick);
        getMainPane().add(erweitertButton);
        pack();
        activeTextComponent = tR;
        initializeFields();
    }

    public void initializeFields() {
        tR.setText( model.getString( ATTR_TERM_COLOR_R ) );
        tG.setText( model.getString( ATTR_TERM_COLOR_G ) );
        tB.setText( model.getString( ATTR_TERM_COLOR_B ) );
        tA.setText( model.getString( ATTR_TERM_COLOR_ALPHA ) );
        if ( tR.getText().equals("") )
            tR.setText( String.valueOf( color.getRed() ) );
        if ( tG.getText().equals("") )
            tG.setText( String.valueOf( color.getGreen() ) );
        if ( tB.getText().equals("") )
            tB.setText( String.valueOf( color.getBlue() ) );
        if ( tA.getText().equals("") )
            tA.setText( String.valueOf( color.getAlpha() ) );
    }

    public void setWidgetColor( Color c ) {
        model.beginTransaction();
        //model.setColor( WidgetModel.ATTR_COLOR, c );
        model.setColor( WidgetModel.ATTR_COLOR,
                        new Color( c.getRed(), c.getGreen(), c.getBlue(), color.getAlpha() ) );
        model.endTransaction();
    }

    public void refuseAllValues() {
        model.beginTransaction();
        model.setColor( WidgetModel.ATTR_COLOR, color );
        model.endTransaction();
    }

    public void getAllValues() {
        int r;
        int g;
        int b;
        int a;
        model.beginTransaction();
        try {
            r = Integer.parseInt( tR.getText() );
            model.remove( ATTR_TERM_COLOR_R );
        } catch(NumberFormatException e) {
            r = color.getRed();
            model.setString( ATTR_TERM_COLOR_R, tR.getText() );
        }
        try {
            g = Integer.parseInt( tG.getText() );
            model.remove( ATTR_TERM_COLOR_G );
        } catch(NumberFormatException e) {
            g = color.getGreen();
            model.setString( ATTR_TERM_COLOR_G, tG.getText() );
        }
        try {
            b = Integer.parseInt( tB.getText() );
            model.remove( ATTR_TERM_COLOR_B );
        } catch(NumberFormatException e) {
            b = color.getBlue();
            model.setString( ATTR_TERM_COLOR_B, tB.getText() );
        }
        try {
            a = Integer.parseInt( tA.getText() );
            model.remove( ATTR_TERM_COLOR_ALPHA );
        } catch(NumberFormatException e) {
            a = color.getAlpha();
            model.setString( ATTR_TERM_COLOR_ALPHA, tA.getText() );
        }
        r = Math.abs(r) % 256;
        g = Math.abs(g) % 256;
        b = Math.abs(b) % 256;
        a = Math.abs(a) % 256;
        model.setColor( WidgetModel.ATTR_COLOR, new Color(r, g, b, a) );
        model.endTransaction();
    }

    public static void main (String[] args) {
        FarbDialog fd = new FarbDialog( null );
        fd.setVisible(true);
    }
}


