package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.*;
import java.awt.event.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.model.*;

public class FarbDialogSheet extends PropertyDialogSheetIA
{
    public final static String ATTR_TERM_COLOR_R = new String( "colortermr" );
    public final static String ATTR_TERM_COLOR_G = new String( "colortermg" );
    public final static String ATTR_TERM_COLOR_B = new String( "colortermb" );
    public final static String ATTR_TERM_COLOR_ALPHA = new String( "colortermalpha" );

    // ColorPicker-Button
    private JButton bColorPick = new JButton( LT( "Color picker" ) );

    // Alle Labels definieren
    private JLabel lR = new JLabel( LT( "Red" ) );
    private JLabel lG = new JLabel( LT( "Green" ) );
    private JLabel lB = new JLabel( LT( "Blue" ) );
    private JLabel lA = new JLabel( LT( "Opacity" ) );

    // Die Textfelder definieren
    // Die Textfelder bestimmen die Breite des Dialogs
    private JTextField tR = new JTextField(15);
    private JTextField tG = new JTextField(15);
    private JTextField tB = new JTextField(15);
    private JTextField tA = new JTextField(15);

    // Eingangsfarbe des Widgets
    Color color = new Color(0,0,0);


    public FarbDialogSheet( PropertyDialog owner, String title) {
        super(owner, title);
        setLayout ( new TableLayout ("f", 10));
        JPanel pFarbe = createSubPanel(LT("Color"));
        pFarbe.setLayout(new TableLayout("lf", 10));

        final WidgetModel wm = (WidgetModel)(owner.getModel());
        color = wm.getColor( WidgetModel.ATTR_COLOR );

        // ActionListener f�r Buttons hinzuf�gen
        bColorPick.addActionListener( new ActionListener(){
            public void actionPerformed(ActionEvent e) {
                Color c = color;
                c = JColorChooser.showDialog(null, LT( "Choose color" ), c);
                try {
                    tR.setText((new Integer(c.getRed())).toString());
                    tG.setText((new Integer(c.getGreen())).toString());
                    tB.setText((new Integer(c.getBlue())).toString());
                    setWidgetColor(wm, c);
                }
                catch(NullPointerException n){}
            }});

        // Sheet zusammenbauen
        pFarbe.add(lR);
        pFarbe.add(tR);
        pFarbe.add(lG);
        pFarbe.add(tG);
        pFarbe.add(lB);
        pFarbe.add(tB);
        pFarbe.add(lA);
        pFarbe.add(tA);

        add(pFarbe);
        add(bColorPick);
    }

    public JComponent getStandardInputTarget() {
        return tR;
    }

    public void loadProperties(Model model) {
        WidgetModel wm = (WidgetModel)model;
        tR.setText( wm.getString( ATTR_TERM_COLOR_R ) );
        tG.setText( wm.getString( ATTR_TERM_COLOR_G ) );
        tB.setText( wm.getString( ATTR_TERM_COLOR_B ) );
        tA.setText( wm.getString( ATTR_TERM_COLOR_ALPHA ) );
        if ( tR.getText().equals("") )
            tR.setText( String.valueOf( color.getRed() ) );
        if ( tG.getText().equals("") )
            tG.setText( String.valueOf( color.getGreen() ) );
        if ( tB.getText().equals("") )
            tB.setText( String.valueOf( color.getBlue() ) );
        if ( tA.getText().equals("") )
            tA.setText( String.valueOf( color.getAlpha() ) );
    }

    public void setWidgetColor( WidgetModel model, Color c ) {
        model.beginTransaction();
        model.setColor( WidgetModel.ATTR_COLOR,
                        new Color( c.getRed(), c.getGreen(), c.getBlue(), color.getAlpha() ) );
        model.endTransaction();
    }
  
/*
    public void refuseAllValues() {
        model.beginTransaction();
        model.setColor( WidgetModel.ATTR_COLOR, color );
        model.endTransaction();
    }
*/
    public void saveProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        Widget widget = WidgetFactory.getPrototype( wm );
        int r;
        int g;
        int b;
        int a;
        wm.beginTransaction();
        try {
            r = Integer.parseInt( tR.getText() );
            wm.remove( ATTR_TERM_COLOR_R );
        } catch(NumberFormatException e) {
            r = color.getRed();
            wm.setString( ATTR_TERM_COLOR_R, tR.getText() );
        }
        try {
            g = Integer.parseInt( tG.getText() );
            wm.remove( ATTR_TERM_COLOR_G );
        } catch(NumberFormatException e) {
            g = color.getGreen();
            wm.setString( ATTR_TERM_COLOR_G, tG.getText() );
        }
        try {
            b = Integer.parseInt( tB.getText() );
            wm.remove( ATTR_TERM_COLOR_B );
        } catch(NumberFormatException e) {
            b = color.getBlue();
            wm.setString( ATTR_TERM_COLOR_B, tB.getText() );
        }
        try {
            a = Integer.parseInt( tA.getText() );
            wm.remove( ATTR_TERM_COLOR_ALPHA );
        } catch(NumberFormatException e) {
            a = color.getAlpha();
            wm.setString( ATTR_TERM_COLOR_ALPHA, tA.getText() );
        }
        r = Math.abs(r) % 256;
        g = Math.abs(g) % 256;
        b = Math.abs(b) % 256;
        a = Math.abs(a) % 256;
        wm.setColor( WidgetModel.ATTR_COLOR, new Color(r, g, b, a) );
        wm.endTransaction();
    }
}


