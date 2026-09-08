//
//  OnChangeScriptSheet.java
//  jpakma
//
//  Created by Stefan Sch�nberger on Tue Nov 11 2003.
//  Copyright (c) 2003 Stefan Sch�nberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.model.*;

public class OnChangeScriptSheet extends PropertyDialogSheetIA {
    private JTextArea script;

    public OnChangeScriptSheet( PropertyDialog owner, String title ) {
        super( owner, title );
        setLayout( new BorderLayout() );
        add( new JScrollPane( script = new JTextArea(),
                              JScrollPane.VERTICAL_SCROLLBAR_AS_NEEDED,
                              JScrollPane.HORIZONTAL_SCROLLBAR_AS_NEEDED ),
             BorderLayout.CENTER );
    }
    
    public JComponent getStandardInputTarget() {
        return script;
    }

    public void loadProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        script.setText( wm.getString( WidgetModel.ATTR_ONCHANGE_SCRIPT ) );
    }
    
    public void saveProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        String s = script.getText().trim();
        if ( s.length()>0 )
            wm.setString( WidgetModel.ATTR_ONCHANGE_SCRIPT, s );
        else
            wm.remove( WidgetModel.ATTR_ONCHANGE_SCRIPT );
    }
}
