package io.github.jeremybcook.nestedbuilder;

import io.github.jeremybcook.nestedbuilder.objects.Person;

public class App {
    public static void main(String[] args) {

        Person p0 = new Person.Builder()
        .name("Jeremy")
        .age(40)
        .build();

        System.out.println(p0.getName());
        System.out.println(p0.getChildrenCount());

        Person person = new Person.Builder()
            .name("John")
            .age(30)
            .child()
                .name("Jane")
                .age(5)
                .child()
                    .name("Jill")
                    .age(1)
                    .done()
                .done()
            .child()
                .name("Jack")
                .age(3)
                .done()
            .build();
        
        System.out.println(person.getName());
        System.out.println(person.getChildrenCount());
        System.out.println(person.getChildByName("John"));
        System.out.println(person.getChildByName("Jane").getChildrenCount());
    }
}
