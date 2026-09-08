package de.uniwuerzburg.physik.pakma.gui.widget;

import java.util.*;
import java.awt.event.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.util.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;


public class GroupSubmenu {
    private Document doc;
    private GroupList groups = null;
    private String title = "Groups";

    public GroupSubmenu( Document doc, String txt ) {
        this.doc = doc;
        this.title = txt;
        groups = new GroupList( doc );
    }
    
    public JMenu getMenu( Model model ) {
        GroupMenu m = buildMenu();

        if ( model==null || m.getItemCount()<=1 )
            return m;

        m.setWidget( model );

        boolean found = false;
        for ( int i=1; i<m.getItemCount(); i++ ) {
            GroupMenuItem item = (GroupMenuItem)m.getItem( i );
            Group g = item.getGroup();
            boolean state = g.hasModel( model );
            item.setState( state );
            found |= state;
        }

        GroupMenuItem item = (GroupMenuItem)m.getItem( 0 );
        item.setState( !found );

        return m;
    }

    protected GroupMenu buildMenu() {
        GroupMenu m = new GroupMenu( title );
        m.add( new GroupMenuItem( m, LocalizedStrings.get( "-none-" ) ) );
        Vector v = groups.getGroups();
        if ( v!=null )
            for ( int i=0; i<v.size(); i++ )
                m.add( new GroupMenuItem( m, (Group)v.get( i ) ) );
        return m;
    }

    protected static class GroupMenuItem extends JCheckBoxMenuItem
        implements ActionListener {
            private Group group;
            private GroupMenu menu;

            public GroupMenuItem( GroupMenu m, Group g ) {
                super( g.getName() );
                this.group = g;
                this.menu = m;
                addActionListener( this );
            }

            public GroupMenuItem( GroupMenu m, String s ) {
                super( s );
                this.menu = m;
                this.group = null;
                addActionListener( this );
            }

            public Group getGroup() {
                return group;
            }

            public GroupMenu getMenu() {
                return menu;
            }

            public void select() {
                menu.setSelection( group );
            }

            public void actionPerformed( ActionEvent e ) {
                select();
            }
        }

    protected static class GroupMenu extends JMenu {
        private Model model = null;

        public GroupMenu( String title ) {
            super( title );
        }

        public void setWidget( Model m ) {
            this.model = m;
        }

        public Model getWidget() {
            return model;
        }

        public void setSelection( Group group ) {
            if ( model==null )
                return;

            for ( int i=1; i<getItemCount(); i++ ) {
                GroupMenuItem item = (GroupMenuItem)getItem( i );
                Group g = item.getGroup();
                if ( group==null ) {
                    g.removeModel( model );
                } else {
                    if ( g==group ) {
                        if ( !g.hasModel( model ) )
                            g.addModel( model );
                        item.setState( true );
                    } else
                        g.removeModel( model );
                }
            }

            ((GroupMenuItem)getItem( 0 )).setState( group==null );
        }
    }
}
