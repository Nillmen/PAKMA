package de.uniwuerzburg.physik.pakma.gui.command;

import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.model.*;

public class HideGroupCommand extends Command {
    protected Document doc;
    protected String group;
    protected boolean hide;

    public HideGroupCommand( Document doc, String group, boolean hide ) {
        this.doc = doc;
        this.group = group;
        this.hide = hide;
    }

    protected void doIt() {
        Model groups = doc.get( "groups" );
        if ( groups==null )
            return;

        String key = "";
        for ( int i=0; i<Integer.MAX_VALUE; i++ ) {
            Object o = groups.get( String.valueOf( i ) );
            if ( o==null )
                return;
            key = o.toString();
            if ( key.equals( group ) )
                break;
            Model grp = doc.get( key );
            o = grp.get( WidgetModel.ATTR_DISPLAY_NAME );
            if ( o!=null && o.toString().equals( group ) )
                break;
        }

        Model m = doc.get( key );
        if ( m==null )
            return;
        Group g = new Group( m );
        boolean prevState = g.isHidden();
        g.setHidden( hide );
        hide = prevState;
    }

    protected void undoIt() {
    }

    public String getDescription() {
        return "Show/Hide group";
    }
}

