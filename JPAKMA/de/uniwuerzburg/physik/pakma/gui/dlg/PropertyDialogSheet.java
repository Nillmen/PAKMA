//
//  PropertyDialogSheet.java
//  jpakma
//
//  Created by Stefan Schoenberger on Wed Sep 18 2002.
//  Copyright (c) 2003 Uni Wuerzburg. All rights reserved.
//

// Schnittstelle erweitert: Konstruktor jetzt mit PropertyDialog
// -> Sheet wei� wo es hingeh�rt, damit Zugriff aufs Model etc. m�glich
// Bernhard Gr�hling

package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.*;
import javax.swing.*;
import javax.swing.border.TitledBorder;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.util.*;


public class PropertyDialogSheet extends JPanel {
    public final static String SCRIPT_SUFFIX = "-script";
    private PropertyDialog owner = null;
    private String title = null;
    private Icon icon = null;

    public PropertyDialogSheet(PropertyDialog owner,  String title, Icon icon ) {
        this.owner = owner;
        this.title = title;
        this.icon = icon;
        setBorder( BorderFactory.createEmptyBorder( 10, 10, 10, 10 ) );
    }

    public PropertyDialogSheet(PropertyDialog owner, String title ) {
        this( owner, title, null );
    }

    public PropertyDialog getOwner() {
        return owner;
    }

    public String getTitle() {
        return title;
    }

    public Icon getIcon() {
        return icon;
    }

    public boolean sheetEnter() {
        return true;
    }

    public boolean sheetLeave() {
        return true;
    }

    public JFrame getInputAssistance() {
        return null;
    }

    public void saveProperties( Model model ) {
    }

    public void loadProperties( Model model ) {
    }

    protected final static String LT( String text ) {
        return LocalizedStrings.get( text );
    }

    protected JPanel createSubPanel( String text ) {
        return createSubPanel( text, new GridBagLayout() );
    }

    protected JPanel createSubPanel( String text, LayoutManager lm ) {
        if ( lm==null )
            lm = new BorderLayout();
        JPanel p = new JPanel( lm );
        p.setBorder( new TitledBorder( LT( text ) ) );
        return p;
    }
    
    // ---------------------------------------------------------------------

    /*
    protected static String loadDouble( WidgetModel wm, String attr ) {
        return loadDouble( wm, attr, 0.0 );
    }

    protected static String loadDouble( WidgetModel wm, String attr, double defValue ) {
        return loadDouble( wm, attr, String.valueOf( defValue ) );
    }

    protected static String loadDouble( WidgetModel wm, String attr, String defValue ) {
        String prop = attr+SCRIPT_SUFFIX;
        if ( wm.contains( prop ) )
            return wm.getString( prop );
        else if ( wm.contains( attr ) )
            return String.valueOf( wm.getDouble( attr ) );
        else
            return defValue;
    }
    */
    
    protected static String loadDouble( WidgetModel wm, String attr ) {
        return loadDouble( wm, attr, wm.getDouble( attr ) );
    }

    protected static String loadDouble( WidgetModel wm, String attr, double defValue ) {
        return loadDouble( wm, attr, String.valueOf( defValue ) );
    }
    
    protected static String loadDouble( WidgetModel wm, String attr, String defValue ) {
        String prop = attr+SCRIPT_SUFFIX;
        if ( wm.contains( prop ) )
            return wm.getString( prop );
        else
            return defValue;
    }

    protected static double saveDouble( WidgetModel wm, String attr, String text ) {
        return saveDouble( wm, attr, text, true );
    }

    protected static double saveDouble( WidgetModel wm, String attr, String text, boolean save ) {
        String prop = attr+SCRIPT_SUFFIX;
        double value = 0.0;
        try {
            value = Double.parseDouble( text );
            if ( save )
                wm.setDouble( attr, value );
            wm.remove( prop );
        } catch ( NumberFormatException e ) {
            value = wm.getDouble( attr );
            wm.setString( prop, text );
        }
        return value;
    }

    protected static String loadInt( WidgetModel wm, String attr ) {
        return loadInt( wm, attr, wm.getInt( attr ) );
    }

    protected static String loadInt( WidgetModel wm, String attr, int defValue ) {
        String prop = attr+SCRIPT_SUFFIX;
        if ( wm.contains( prop ) )
            return wm.getString( prop );
        else
            return String.valueOf( defValue );
    }

    protected static double saveInt( WidgetModel wm, String attr, String text ) {
        return saveInt( wm, attr, text, true );
    }

    protected static int saveInt( WidgetModel wm, String attr, String text, boolean save ) {
        String prop = attr+SCRIPT_SUFFIX;
        int value = 0;
        try {
            value = Integer.parseInt( text );
            if ( save )
                wm.setInt( attr, value );
            wm.remove( prop );
        } catch ( NumberFormatException e ) {
            value = wm.getInt( attr );
            wm.setString( prop, text );
        }
        return value;
    }
}
