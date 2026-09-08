package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.WidgetModel;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;


public class DialogColorAction extends DialogActionBase {
	
    public DialogColorAction( WidgetModel model ) {
    	super( model );
    }
	
    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ContextMenuItem ) {
            (new FarbDialog( model )).show();
        }
    }
}
