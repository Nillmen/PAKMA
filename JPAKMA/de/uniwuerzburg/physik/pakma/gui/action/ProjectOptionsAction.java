package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;
import de.uniwuerzburg.physik.pakma.model.*;

public class ProjectOptionsAction extends ActionStrategy {
    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ToolBarButton ) {
            ToolBarButton b = (ToolBarButton)e.getSource();
            View v = b.getView();
            Document doc = v.getDocument();
            WidgetModel m = (WidgetModel)doc.get( SettingsModel.MODEL_SETTINGS );
            if ( m==null ) {
                doc.put( m = new SettingsModel( doc ) );
            }
            AbstractDialog dlg = new ProjectOptionsDialog( m );
            dlg.show();
        }
    }
}
