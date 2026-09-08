//
//  NotificationCenter.java
//  jpakma
//
//  Created by Stefan Sch�nberger on Mon May 17 2004.
//  Copyright (c) 2004 Stefan Sch�nberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.model;

import java.util.*;
import de.uniwuerzburg.physik.pakma.gui.Application;


public class NotificationCenter {
    private final static boolean DEBUG = false;
    private static NotificationCenter sharedCenter = new NotificationCenter();
    protected Hashtable queues = new Hashtable( 63 );

    private static class NotificationQueue {
        private String key;
        private Hashtable members = new Hashtable();

        public NotificationQueue( String key ) {
            this.key = key;
        }

        public boolean isEmpty() {
            return members.isEmpty();
        }
        
        public void add( Subscriber sub ) {
            if ( members.get( sub )==null ) {
                members.put( sub, sub );
            }
        }

        public void remove( Subscriber sub ) {
            members.remove( sub );
        }

        public void notifyAll( Object source, Object data ) {
            Enumeration e = members.elements();
            while ( e.hasMoreElements() ) {
                Subscriber s = (Subscriber)e.nextElement();
                try {
                    s.notificationEvent( source, key, data );
                } catch ( Exception ex ) {
                }
            }
        }
    }

    protected NotificationCenter() {
    }

    public final static NotificationCenter sharedCenter() {
        return sharedCenter;
    }

    public void subscribe( Subscriber sub, String notification ) {
        if ( sub==null || notification==null )
            return;
        if ( DEBUG )
            System.out.println( "NotificationCenter.subscribe: "
                                +(sub.getClass().getName())
                                +" to '"+notification+"'" );
        NotificationQueue q = (NotificationQueue)queues.get( notification );
        if ( q==null ) {
            q = new NotificationQueue( notification );
            queues.put( notification, q );
        }
        q.add( sub );
    }

    public void unsubscribe( Subscriber sub, String notification ) {
        if ( sub==null || notification==null )
            return;
        if ( DEBUG )
            System.out.println( "NotificationCenter.unsubscribe: "
                                +(sub.getClass().getName())
                                +" from '"+notification+"'" );
        NotificationQueue q = (NotificationQueue)queues.get( notification );
        if ( q!=null ) {
            q.remove( sub );
            if ( q.isEmpty() )
                queues.remove( notification );
        }
    }

    public void unsubscribe( Subscriber sub ) {
        if ( sub==null )
            return;
        if ( DEBUG )
            System.out.println( "NotificationCenter.unsubscribe: "
                                +(sub.getClass().getName()) );
        for ( Enumeration e = queues.keys(); e.hasMoreElements(); ) {
            unsubscribe( sub, (String)e.nextElement() );
        }
    }

    public void publish( Object sender, String notification, Object data ) {
        if ( sender==null || notification==null )
            return;
        if ( DEBUG )
            System.out.println( "NotificationCenter.publish: '"+notification+"'" );
        NotificationQueue q = (NotificationQueue)queues.get( notification );
        if ( q!=null )
            q.notifyAll( sender, data );
    }
    
    public void dispatchModelUpdate( Model m ) {
        Document d = Application.getApplication().getDocument();
        if ( d!=null )
            d.fireModelChangeEvent( m );
    }
}
