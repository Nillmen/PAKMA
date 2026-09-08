//
//  Subscriber.java
//  jpakma
//
//  Created by Stefan Sch�nberger on Mon May 17 2004.
//  Copyright (c) 2004 Stefan Sch�nberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.model;

public interface Subscriber {
    public void notificationEvent( Object source, String notification, Object data );
}
