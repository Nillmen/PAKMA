//
//  GroupEvent.java
//  jpakma
//
//  Created by Stefan Sch�nberger on Thu Dec 12 2002.
//  Copyright (c) 2002 __MyCompanyName__. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui;


public class GroupEvent {
    private GroupList sender;

    public GroupEvent( GroupList sender ) {
        this.sender = sender;
    }

    public GroupList getSender() {
        return sender;
    }
}
