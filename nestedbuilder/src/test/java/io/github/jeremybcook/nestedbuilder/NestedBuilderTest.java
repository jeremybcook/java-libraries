package io.github.jeremybcook.nestedbuilder;

import static org.junit.Assert.*;

import org.junit.Test;

import io.github.jeremybcook.nestedbuilder.objects.Person;

public class NestedBuilderTest {
    @Test
    public void attachesChildrenAtEachNestingLevel() {
        Person parent = new Person.Builder().name("Parent")
            .child().name("Child")
                .child().name("Grandchild").done()
            .done()
            .build();
        assertEquals("Child", parent.getChild(0).getName());
        assertEquals("Grandchild", parent.getChild(0).getChild(0).getName());
    }

    @Test
    public void failsWhenParentOrAttachmentIsInvalid() {
        try {
            new Person.Builder().name("Child").done();
            fail("A parent is required");
        } catch (IllegalStateException expected) {
            assertTrue(expected.getMessage().contains("Parent"));
        }
        try {
            new Person.Builder().name("Child").withParentBuilder(new Person.Builder()).done();
            fail("A missing attachment method must not be ignored");
        } catch (IllegalStateException expected) {
            assertTrue(expected.getMessage().contains("attach"));
        }
    }
}
