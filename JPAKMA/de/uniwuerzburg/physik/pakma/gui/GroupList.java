//
//  GroupList.java
//  jpakma
//
//  Created by Stefan Schoenberger on Thu Dec 12 2002.
//  Copyright (c) 2002 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui;


import java.util.Iterator;
import java.util.Vector;

import de.uniwuerzburg.physik.pakma.model.*;

public class GroupList {
    private Document doc;
    private Vector groupList = null;
    private Vector listeners = null;
    private GroupWatcher watcher = null;
    private String title = "Groups";

    public GroupList( Document doc ) {
        this.doc = doc;
        watcher = new GroupWatcher( this );
        groupList = buildGroupList( watcher.getGroups() );
    }

    public Vector getGroups() {
        return groupList;
    }
    
    public synchronized void addChangeListener( GroupEventListener listener ) {
        if ( listeners==null )
            listeners = new Vector();
        if ( !listeners.contains( listener ) )
            listeners.add( listener );
    }

    public synchronized void removeChangeListener( GroupEventListener listener ) {
        if ( listeners!=null ) {
            listeners.remove( listener );
            if ( listeners.isEmpty() )
                listeners = null;
        }
    }

    public boolean hasChangeListeners() {
        return listeners!=null;
    }

    protected void fireChangeEvent( GroupEvent event ) {
        if ( listeners!=null ) {
            Iterator i = listeners.iterator();
            while ( i.hasNext() ) {
                GroupEventListener l = (GroupEventListener)i.next();
                l.groupChangeEvent( event );
            }
        }
    }
    
    protected Vector buildGroupList( Model groups ) {
        Vector v = new Vector();

        if ( doc==null || groups==null )
            return v;

        for ( int i=0; i<Integer.MAX_VALUE; i++ ) {
            String idx = String.valueOf( i );
            Object o = groups.get( idx );
            if ( o==null )
                break;
            String key = o.toString();
            Model m =  doc.get( key );
            if ( m!=null ) {
                Group g = new Group( m );
                v.add( g );
            }
        }

        return v;
    }

    private class GroupWatcher implements DocumentAccessEventListener, ModelAccessEventListener {
        private GroupList gl;
        private Model groups = null;
        
        public GroupWatcher( GroupList groupList ) {
            this.gl = groupList;
            if ( doc!=null )
                doc.addAccessListener( this );
            hookToGroupsModel();
        }

        public Model getGroups() {
            return groups;
        }
        
        public void documentAccessEvent( DocumentAccessEvent e ) {
            if ( e.getID()!=DocumentAccessEvent.GET_EVENT ) {
                Model m = e.getModel();
                if ( m!=null && "groups".equals( m.getName() ) ) {
                    if ( groups==null || m!=groups )
                        hookToGroupsModel();
                    groupList = buildGroupList( groups );
                    fireChangeEvent( new GroupEvent( gl ) );
                }
            }
        }

        public void modelAccessEvent( ModelAccessEvent e ) {
            if ( e.getID()!=DocumentAccessEvent.GET_EVENT ) {
                // Gruppenliste hat sich geaendert
                groupList = buildGroupList( groups );
                fireChangeEvent( new GroupEvent( gl ) );
            }
        }

        protected synchronized void hookToGroupsModel() {
            if ( groups!=null )
                groups.removeAccessListener( this );
            groups = doc.get( "groups" );
            if ( groups!=null )
                groups.addAccessListener( this );
        }

        protected void finalize() throws Throwable {
            super.finalize();
            if ( doc!=null )
                doc.removeAccessListener( this );
            if ( groups!=null )
                groups.removeAccessListener( this );
        }
    }
}
