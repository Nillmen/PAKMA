package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;

public class GroupListAction extends ActionStrategy {
    public final static String ATTR_GROUP_VIEWER = "groupViewer";

    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ToolBarButton ) {
            ToolBarButton b = (ToolBarButton)e.getSource();
            View v = b.getView().getCurrentView();
            GroupFrame gf = (GroupFrame)Application.getAttribute( ATTR_GROUP_VIEWER );
            if ( gf==null ) {
                WidgetPanel p = (WidgetPanel)v.getAttribute( View.VIEW_ATTR_CANVAS );
                if ( p!=null ) {
                    gf = new GroupFrame( p, v.isPresentationMode() );
                    Application.setAttribute( ATTR_GROUP_VIEWER, gf );
                }
            }
            if ( gf!=null )
                gf.show();
        }
    }
    
    public static GroupFrame getGroupFrame() {
        return (GroupFrame)Application.getAttribute( ATTR_GROUP_VIEWER );
    }
}

