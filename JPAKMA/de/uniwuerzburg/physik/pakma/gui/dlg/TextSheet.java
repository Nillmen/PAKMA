package de.uniwuerzburg.physik.pakma.gui.dlg;

import javax.swing.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.model.*;

public class TextSheet extends PropertyDialogSheetIA
{
    private JCheckBox cScript = new JCheckBox( LT( "Script mode" ) );
    private JLabel lText = new JLabel( LT( "Text:" ) );
    private JTextField tText = new JTextField( 15 );

    public TextSheet( PropertyDialog owner, String title ) {
        super( owner, title );
        setLayout( new TableLayout( "f", 10 ) );
        
        JPanel pText = createSubPanel( LT( "Text" ) );
        pText.setLayout( new TableLayout( "lf", 10 ) );
        pText.add( lText );
        pText.add( tText );
        add( pText );
        add( cScript );
    }

    public JComponent getStandardInputTarget() {
        return tText;
    }

    public void loadProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;

        tText.setText( wm.getString( TextWidget.ATTR_TEXT_SCRIPT ) );
        boolean b = tText.getText().equals( "" );
        if ( b )
            tText.setText( wm.getString( TextWidget.ATTR_TEXT ) );
        cScript.setSelected( !b );
    }

    public void saveProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        Widget widget = WidgetFactory.getPrototype( wm );

        Command cmd = new EditTextWidgetCommand( wm, tText.getText() );
        cmd.execute( null );
        if ( cScript.isSelected() ) {
            wm.setString( TextWidget.ATTR_TEXT_SCRIPT, tText.getText() );	
        } else {
            wm.remove( TextWidget.ATTR_TEXT_SCRIPT );
        }   
    }
}


