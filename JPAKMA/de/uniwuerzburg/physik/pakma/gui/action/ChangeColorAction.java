package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.*;
import java.awt.event.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.model.WidgetModel;


public class ChangeColorAction extends ActionStrategy {
    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ContextMenuItem ) {
            Widget w = ((ContextMenuItem)e.getSource()).getWidget();
            WidgetModel m = w.getModel();
            View v = w.getView();
            Color c = m.getColor( WidgetModel.ATTR_COLOR );
            if ( c==null )
                c = Color.black;
            c = JColorChooser.showDialog( null, LT( "Choose color" ), c );
            if ( c!=null )
                v.execute( new ColorWidgetCommand( m, c ) );
        }
    }
}
