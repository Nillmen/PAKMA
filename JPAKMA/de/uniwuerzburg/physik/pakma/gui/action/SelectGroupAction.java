package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.*;
import java.awt.event.*;
import javax.swing.*;
import java.util.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.model.WidgetModel;
import de.uniwuerzburg.physik.pakma.model.Document;
import de.uniwuerzburg.physik.pakma.model.Model;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;


public class SelectGroupAction extends ActionStrategy {
    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ContextMenuItem ) {
            Widget w = ((ContextMenuItem)e.getSource()).getWidget();
            WidgetModel m = w.getModel();
            View v = w.getView();
            Color c = m.getColor( WidgetModel.ATTR_COLOR );
        }
    }

    protected Vector getGroups( Document doc ) {
        Iterator i = doc.getIterator();
        Vector g = new Vector();

        while ( i.hasNext() ) {
            String key = i.next().toString();
            if ( key.startsWith( "group" ) ) {
                Model m = doc.get( key );
                if ( m!=null )
                    g.add( m );
            }
        }

        return g;
    }
}
